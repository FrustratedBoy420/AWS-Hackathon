"""Exercise enabled local models before accepting a session. No recordings or database."""
from __future__ import annotations

import time

from server import adapter
from server.asr import SpeechEngine
from server.contracts import Rejection, SessionState, Utterance
from server.pipeline import AgentFn


def warmup(speech: SpeechEngine | None, agent: AgentFn | None) -> dict[str, int]:
    times = {}
    if speech:
        start = time.monotonic()
        speech.detector()(bytes(1024))
        times["vad"] = round((time.monotonic() - start) * 1000)
        start = time.monotonic()
        # Bypass silence trimming for this synthetic sample so the decoder actually runs.
        if speech.warm_decoder:
            speech.warm_decoder()
        else:
            speech.recognize(bytes(32000))
        times["asr"] = round((time.monotonic() - start) * 1000)
    if agent:
        state = SessionState(session_id="warmup")
        utt = Utterance(id="demo", session_id=state.session_id, seq=1, text="Namaste.",
                        origin="typed", start_ms=0, end_ms=1, segment_key="demo")
        start = time.monotonic()
        result = adapter.from_model(agent(state, utt), state, utt)
        if isinstance(result, Rejection) or result.op != "no_change":
            raise RuntimeError("Unexpected warm-up proposal for a greeting")
        times["agent"] = round((time.monotonic() - start) * 1000)
    return times
