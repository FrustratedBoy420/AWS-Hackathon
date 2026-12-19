"""Run with python -m unittest -v test_voice. No weights or microphone needed."""

from contextlib import nullcontext
from pathlib import Path
from struct import pack
from threading import Event
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import wave

from voice import VoiceWorker, silero_vad


def frame(value):
    return pack("<h", value) * 512


SILENCE = frame(0)
SPEECH = frame(1000)


class FakeASR:
    def __init__(self):
        self.audio = []
        self.paths = []

    def transcribe(self, path, *, return_hypotheses):
        assert return_hypotheses is True
        self.paths.append(Path(path))
        with wave.open(path, "rb") as wav:
            assert wav.getparams()[:3] == (1, 2, 16000)
            self.audio.append(wav.readframes(wav.getnframes()))
        return [SimpleNamespace(text=f"प्याज़ {len(self.audio)}")]


class TestVoice(unittest.TestCase):
    def worker(self, **kwargs):
        self.model = FakeASR()
        self.vad = Mock(side_effect=lambda f: 0.5 if f == SPEECH else 0.1)
        worker = VoiceWorker(self.vad, self.model, **kwargs)
        self.addCleanup(worker.stop)
        return worker

    def test_pre_roll_short_pause_and_rounded_cutoff(self):
        worker = self.worker(pre_roll_ms=33, end_silence_ms=33)
        stream = frame(1) + frame(2) + frame(3) + SPEECH + SILENCE + SPEECH + SILENCE
        self.assertEqual(worker.feed(stream[:1]), [])
        self.assertEqual(worker.feed(stream[1:]), [])
        jobs = worker.feed(SILENCE)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(worker.stop(), [])
        self.assertEqual(jobs[0].result(), "प्याज़ 1")
        self.assertEqual(self.model.audio, [stream[1024:] + SILENCE])
        self.assertFalse(self.model.paths[0].exists())

    def test_no_speech(self):
        worker = self.worker()
        self.assertEqual(worker.feed(SILENCE * 10 + b"\0\0"), [])
        self.assertEqual(worker.stop(), [])
        self.assertEqual(self.model.audio, [])

    def test_flush_partial_tail_exactly_once(self):
        worker = self.worker(pre_roll_ms=0)
        self.assertEqual(worker.feed(SILENCE + SPEECH + b"\x01\x02"), [])
        job, = worker.stop()
        self.vad.assert_called_with(b"\x01\x02" + bytes(1022))
        self.assertEqual(job.result(), "प्याज़ 1")
        self.assertEqual(self.model.audio, [SPEECH + b"\x01\x02"])
        self.assertEqual(worker.stop(), [])
        with self.assertRaises(RuntimeError):
            worker.feed(SPEECH)

    def test_recover_split_sample_and_detect_short_final_speech(self):
        worker = self.worker()
        self.vad.side_effect = lambda f: 1.0
        worker.feed(b"x")
        with self.assertRaises(ValueError):
            worker.stop()
        worker.feed(b"y")
        worker.stop()[0].result()
        self.assertEqual(self.model.audio, [b"xy"])

    def test_capture_continues_during_asr_in_order(self):
        worker = self.worker(end_silence_ms=32)
        started, release = Event(), Event()
        original = self.model.transcribe

        def slow(*args, **kwargs):
            started.set()
            if not release.wait(3):
                raise TimeoutError("Capture blocked waiting for ASR")
            return original(*args, **kwargs)

        self.model.transcribe = slow
        try:
            jobs = worker.feed(SPEECH + SILENCE)
            self.assertTrue(started.wait(2))
            jobs.extend(worker.feed(SPEECH * 2 + SILENCE + SPEECH * 3))
            jobs.extend(worker.stop(wait=False))
            self.assertFalse(any(job.done() for job in jobs))
        finally:
            release.set()
        self.assertEqual([j.result(3) for j in jobs], ["प्याज़ 1", "प्याज़ 2", "प्याज़ 3"])
        self.assertEqual(self.model.audio, [SPEECH + SILENCE, SPEECH * 2 + SILENCE, SPEECH * 3])

    def test_failed_asr_cleans_up_and_next_job_runs(self):
        worker = self.worker(end_silence_ms=32)
        original = self.model.transcribe

        def fail_once(path, **kwargs):
            if not self.model.paths:
                self.model.paths.append(Path(path))
                raise OSError("ASR failed")
            return original(path, **kwargs)

        self.model.transcribe = fail_once
        first, second = worker.feed((SPEECH + SILENCE) * 2)
        with self.assertRaises(OSError):
            first.result(3)
        self.assertFalse(self.model.paths[0].exists())
        self.assertEqual(second.result(3), "प्याज़ 1")

    def test_silero_normalization(self):
        class Tensor(list):
            def __truediv__(self, other):
                return [v / other for v in self]

        torch = SimpleNamespace(inference_mode=nullcontext, float32=float,
                                tensor=lambda x, dtype: Tensor(x))
        model = Mock()
        model.return_value.item.return_value = 0.7
        with patch.dict("sys.modules", {"torch": torch}):
            score = silero_vad(model)
            self.assertEqual(score(pack("<hh", -32768, 32767) + bytes(1020)), 0.7)
        model.reset_states.assert_called_once_with()
        model.assert_called_once_with([-1, 32767 / 32768] + [0] * 510, 16000)

    def test_invalid_settings(self):
        for config in (dict(pre_roll_ms=-1), dict(end_silence_ms=0), dict(threshold=2)):
            with self.assertRaises(ValueError):
                self.worker(**config)


if __name__ == "__main__":
    unittest.main()
