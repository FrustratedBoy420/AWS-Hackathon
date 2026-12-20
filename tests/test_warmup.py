import json

import pytest

from server.asr import SpeechEngine
from server.warmup import warmup


def test_warmup_exercises_enabled_stages_without_a_session() -> None:
    frames = []
    speech = SpeechEngine(lambda pcm: ("", "hi"), lambda: lambda frame: frames.append(frame))
    times = warmup(speech, lambda state, u: json.dumps({
        "op": "no_change", "quote": u.text, "reason": "greeting"}))
    assert set(times) == {"vad", "asr", "agent"}
    assert frames == [bytes(1024)]


def test_warmup_fails_before_capture_on_invalid_response() -> None:
    with pytest.raises(RuntimeError, match="proposal"):
        warmup(None, lambda state, u: "invalid")
