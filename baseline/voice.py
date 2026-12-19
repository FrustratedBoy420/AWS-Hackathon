"""Single-stream local adapter. The caller owns capture and both loaded models.

    worker = VoiceWorker(silero_vad(vad_model), asr_model)
    pending = []
    try:
        for chunk in source:  # raw 16 kHz mono signed PCM16LE
            pending.extend(worker.feed(chunk))
    finally:
        pending.extend(worker.stop())
    for job in pending:
        print(job.result())

For live use, pass each new future to a FIFO consumer off the capture thread.
Use one producer per worker. Limit session duration and monitor backlog because
the pending ASR queue and uninterrupted speech buffer have no hard limit.
"""

from collections import deque
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from math import ceil
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
import wave

RATE = 16_000
FRAME = Struct("<512h")
FRAME_MS = 32


def silero_vad(model) -> Callable[[bytes], float]:
    """Wrap a dedicated, preloaded CPU Silero model for one continuous stream."""
    import torch

    model.reset_states()

    def score(frame: bytes) -> float:
        with torch.inference_mode():
            samples = torch.tensor(FRAME.unpack(frame), dtype=torch.float32)
            return model(samples / 32768.0, RATE).item()

    return score


def transcribe(model, pcm: bytes) -> str:
    """Run a preloaded SraVaani 1.5 model, cleaning up even on ASR failure."""
    with TemporaryDirectory(prefix="miraaz-") as directory:
        path = str(Path(directory) / "utterance.wav")
        with wave.open(path, "wb") as wav:
            wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            wav.writeframes(pcm)
        return model.transcribe(path, return_hypotheses=True)[0].text


class VoiceWorker:
    """Segment on the producer thread, then serialize ASR on a separate thread.

    Durations round up to 32 ms frames. Each segment includes the end silence.
    Silence already sent to ASR is never reused as pre-roll for another segment.
    """

    def __init__(self, vad: Callable[[bytes], float], model, *,
                 pre_roll_ms: int = 160, end_silence_ms: int = 480,
                 threshold: float = 0.5):
        if pre_roll_ms < 0 or end_silence_ms <= 0 or not 0 < threshold <= 1:
            raise ValueError("Require pre-roll >= 0, silence > 0 and 0 < threshold <= 1")
        self._vad = vad
        self._model = model
        self._threshold = threshold
        self._history = deque(maxlen=ceil(pre_roll_ms / FRAME_MS))
        self._end_frames = ceil(end_silence_ms / FRAME_MS)
        self._quiet = 0
        self._speech = bytearray()
        self._tail = b""
        self._closed = False
        self._pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="miraaz-asr")

    def _emit(self, jobs):
        jobs.append(self._pool.submit(transcribe, self._model, bytes(self._speech)))
        self._speech.clear()
        self._quiet = 0

    def _accept(self, frame, jobs):
        # Pad only the final VAD input. Keep the original sample count in the WAV.
        if self._vad(frame.ljust(FRAME.size, b"\0")) >= self._threshold:
            if not self._speech:
                self._speech.extend(b"".join(self._history))
                self._history.clear()
            self._quiet = 0
        elif not self._speech:
            self._history.append(frame)
            return
        else:
            self._quiet += 1

        self._speech.extend(frame)
        if self._quiet >= self._end_frames:
            self._emit(jobs)

    def feed(self, pcm: bytes) -> list[Future[str]]:
        """Accept any chunk size, including split samples. Never wait for ASR."""
        if self._closed:
            raise RuntimeError("Cannot feed a stopped stream")
        data = self._tail + pcm
        complete = len(data) - len(data) % FRAME.size
        self._tail = data[complete:]
        jobs = []
        for offset in range(0, complete, FRAME.size):
            self._accept(data[offset:offset + FRAME.size], jobs)
        return jobs

    def stop(self, *, wait: bool = True) -> list[Future[str]]:
        """Flush once. Return only new jobs. A dangling byte needs its other half."""
        if len(self._tail) % 2:
            raise ValueError("Incomplete PCM16 sample at end of stream")
        jobs = []
        try:
            if not self._closed:
                self._closed = True
                if self._tail:
                    self._accept(self._tail, jobs)
                if self._speech:
                    self._emit(jobs)
        finally:
            self._tail = b""
            self._history.clear()
            self._pool.shutdown(wait=wait)
        return jobs
