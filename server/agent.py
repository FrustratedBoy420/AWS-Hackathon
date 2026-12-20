"""Opt-in local Strands inference. The pipeline runs this callable in a worker thread."""
from __future__ import annotations

import asyncio
from threading import Lock

import httpx
from strands import Agent
from strands.models.llamacpp import LlamaCppModel

from server.agent_context import SYSTEM_PROMPT, response_schema, user_message
from server.contracts import SessionState, Utterance


class LocalAgent:
    def __init__(self, port: int = 8080, timeout: float = 20.0) -> None:
        if not 1 <= port <= 65535 or timeout <= 0:
            raise ValueError("Invalid local model port or timeout")
        self.url = f"http://127.0.0.1:{port}"
        self.timeout = timeout
        self._slot = Lock()
        self.attempts = 0

    async def ready(self) -> bool:
        async with httpx.AsyncClient(timeout=1, trust_env=False) as client:
            try:
                return (await client.get(self.url + "/health")).is_success
            except httpx.HTTPError:
                return False

    def __call__(self, state: SessionState, utt: Utterance) -> str:
        # llama-server runs one slot. Bound queue wait as well as generation.
        if not self._slot.acquire(timeout=self.timeout):
            raise TimeoutError("Local model busy")
        try:
            return asyncio.run(self._turn(state, utt))
        finally:
            self._slot.release()

    async def _turn(self, state: SessionState, utt: Utterance) -> str:
        # The provider owns an async HTTP client tied to this worker's event loop.
        model = LlamaCppModel(
            base_url=self.url, timeout=self.timeout,
            params={"temperature": 0, "max_tokens": 384, "json_schema": response_schema(state)},
        )
        try:
            for attempt in range(2):
                self.attempts = attempt + 1
                try:
                    async with asyncio.timeout(self.timeout):
                        agent = Agent(model=model, system_prompt=SYSTEM_PROMPT,
                                      callback_handler=None, retry_strategy=None)
                        result = await agent.invoke_async(user_message(state, utt))
                        return str(result).strip()
                except Exception:
                    if attempt:
                        raise
            raise RuntimeError("No model result")
        finally:
            await model.client.aclose()
