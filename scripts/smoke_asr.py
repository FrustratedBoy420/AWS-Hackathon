"""Smoke test: faster-whisper small on CPU (INT8) with vad_filter=True, on synthetic speech.

The test audio is made on this machine with Windows System.Speech text-to-speech
(16 kHz, mono, 16-bit). No family recording is used. Only English voices are installed
on the demo laptop, so the Hinglish line is read with an English voice: its transcript
says nothing about Hindi accuracy. This checks load time, that transcription runs, and
the real-time factor (RTF = transcription seconds / audio seconds).

Run from the repo root:
    .venv\\Scripts\\python.exe scripts\\smoke_asr.py
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "models" / "faster-whisper-small"
OUT = ROOT / "data" / "smoke"  # git-ignored

CLIPS = {
    "english": "Add two spoons of ghee. Now add the carrots and roast them. "
               "Actually, it was two and a half spoons of ghee, not two.",
    "hinglish": "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha.",
}

PS_TTS = r"""
param([string]$Path, [string]$Text, [string]$Voice)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
if ($Voice) { $s.SelectVoice($Voice) }
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
$s.SetOutputToWaveFile($Path, $fmt)
$s.Speak($Text)
$s.Dispose()
"""


def synth(path: Path, text: str, voice: str) -> np.ndarray:
    """Write a 16 kHz mono PCM16 WAV with Windows TTS and return it as float32 samples in [-1, 1].

    The samples go to faster-whisper as an array, the same way the server will pass
    microphone PCM. Passing a file path makes faster-whisper 1.2.1 decode with PyAV, and
    PyAV 19.1.0 (installed here) rejects its `metadata_errors` argument (MEMORY.md).
    """
    script = OUT / "tts.ps1"
    script.write_text(PS_TTS, encoding="utf-8")
    subprocess.run(  # noqa: S603
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),  # noqa: S607
         "-Path", str(path), "-Text", text, "-Voice", voice],
        check=True, capture_output=True,
    )
    with wave.open(str(path), "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (16000, 1, 2):
            raise ValueError("TTS did not write 16 kHz mono PCM16")
        pcm = w.readframes(w.getnframes())
    return np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice", default="Microsoft Zira Desktop")
    ap.add_argument("--threads", type=int, default=0, help="ctranslate2 cpu_threads; 0 = library default")
    ap.add_argument("--languages", default="auto,hi,en", help="comma list of language settings; auto = detect")
    args = ap.parse_args()
    languages = [None if x == "auto" else x for x in args.languages.split(",")]
    if not (MODEL_DIR / "model.bin").exists():
        print(f"Missing {MODEL_DIR}. See WORKFLOWS.md section 1.", file=sys.stderr)
        return 2
    OUT.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    from faster_whisper import (
        WhisperModel,  # imported here so the import time is part of the load time
    )

    model = WhisperModel(str(MODEL_DIR), device="cpu", compute_type="int8", cpu_threads=args.threads)
    load_s = time.perf_counter() - t0
    print(f"faster-whisper small loaded (CPU, int8) in {load_s:.2f} s")

    for name, text in CLIPS.items():
        audio = synth(OUT / f"tts-{name}.wav", text, args.voice)
        dur = len(audio) / 16000
        for language in languages:
            t1 = time.perf_counter()
            segments, info = model.transcribe(audio, language=language, beam_size=1, vad_filter=True)
            got = " ".join(s.text.strip() for s in segments)  # the generator does the work
            secs = time.perf_counter() - t1
            row = {
                "clip": name, "voice": args.voice, "threads": args.threads, "audio_s": round(dur, 2),
                "language_arg": language,
                "detected": info.language, "detected_p": round(info.language_probability, 2),
                "seconds": round(secs, 2), "rtf": round(secs / dur, 3), "reference": text, "transcript": got,
            }
            print(json.dumps(row, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
