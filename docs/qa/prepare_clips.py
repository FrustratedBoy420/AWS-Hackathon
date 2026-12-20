"""Prepare consented T14 clips for `python -m scripts.evaluate --clips`.

Reads 01.* to 12.* (any audio format the `av` package decodes) from SOURCE, and writes 16 kHz
mono PCM16 copies named 01.wav to 12.wav into TARGET. The originals are never changed (T12 keeps
the WAVs unchanged). Prints only file names, durations and formats: never audio or transcripts.

Usage, from the repository root on the demo laptop:
    python docs/qa/prepare_clips.py data/clips data/eval-clips
    python -m scripts.evaluate --clips data/eval-clips
"""

from __future__ import annotations

import argparse
import sys
import wave
from pathlib import Path

import av
import numpy as np

RATE = 16_000
CASES = [f"{i:02d}" for i in range(1, 13)]


def find(source: Path, case: str) -> Path | None:
    hits = sorted(p for p in source.iterdir() if p.is_file() and p.stem == case)
    return hits[0] if hits else None


def convert(src: Path, dst: Path) -> float:
    """Decode, downmix and resample to 16 kHz mono PCM16. Returns the duration in seconds."""
    resampler = av.AudioResampler(format="s16", layout="mono", rate=RATE)
    chunks: list[np.ndarray] = []
    with av.open(str(src)) as container:
        if not container.streams.audio:
            raise ValueError("no audio stream")
        for frame in container.decode(audio=0):
            chunks += [f.to_ndarray().reshape(-1) for f in resampler.resample(frame)]
        chunks += [f.to_ndarray().reshape(-1) for f in resampler.resample(None)]
    pcm = np.concatenate(chunks).astype("<i2") if chunks else np.zeros(0, "<i2")
    if pcm.size == 0:
        raise ValueError("no audio decoded")
    with wave.open(str(dst), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(pcm.tobytes())
    return pcm.size / RATE


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="folder with the consented originals")
    parser.add_argument("target", type=Path, help="new folder for the 16 kHz copies")
    args = parser.parse_args()
    if args.source.resolve() == args.target.resolve():
        parser.error("target must differ from source, so the originals stay unchanged")
    missing = [c for c in CASES if find(args.source, c) is None]
    if missing:
        parser.error("missing clips: " + ", ".join(missing))
    args.target.mkdir(parents=True, exist_ok=True)
    failed = 0
    for case in CASES:
        src = find(args.source, case)
        if src is None:  # checked above; kept for the type checker
            continue
        try:
            seconds = convert(src, args.target / f"{case}.wav")
            print(f"{case}: {src.name} -> {case}.wav  {seconds:.1f} s  16 kHz mono PCM16")
        except (ValueError, av.FFmpegError) as exc:
            failed += 1
            print(f"{case}: {src.name} FAILED ({exc})")
    print(f"{12 - failed} of 12 prepared")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
