from types import SimpleNamespace

import pytest

from app.tasks import llm_tasks


class FakeBot:
    def __init__(self, token: str) -> None:
        self.token = token
        self.sent_messages: list[tuple[int, str]] = []
        self.session = SimpleNamespace(close=self._close)

    async def send_message(self, chat_id: int, text: str) -> None:
        self.sent_messages.append((chat_id, text))

    async def _close(self) -> None:
        return None


@pytest.mark.asyncio
async def test_deliver_llm_response_returns_fallback_on_openrouter_error(monkeypatch) -> None:
    bot = FakeBot("token")

    async def raise_openrouter(_: str) -> str:
        raise RuntimeError("OpenRouter request failed.")

    monkeypatch.setattr(llm_tasks, "call_openrouter", raise_openrouter)
    monkeypatch.setattr(llm_tasks, "Bot", lambda token: bot)

    result = await llm_tasks._deliver_llm_response(123, "prompt")

    assert result == "Не удалось получить ответ от LLM. Попробуйте повторить запрос позже."
    assert bot.sent_messages == [(123, result)]
