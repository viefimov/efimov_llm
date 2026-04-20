from types import SimpleNamespace

import pytest
from aiogram.filters import CommandObject

from app.bot import handlers


class FakeMessage:
    def __init__(self, text: str, user_id: int = 1001, chat_id: int = 2002) -> None:
        self.text = text
        self.from_user = SimpleNamespace(id=user_id)
        self.chat = SimpleNamespace(id=chat_id)
        self.answers: list[str] = []

    async def answer(self, text: str) -> None:
        self.answers.append(text)


@pytest.mark.asyncio
async def test_token_handler_saves_token(fake_redis, monkeypatch) -> None:
    token = "header.payload.signature"
    message = FakeMessage(text=f"/token {token}")

    monkeypatch.setattr(handlers, "get_redis", lambda: fake_redis)
    monkeypatch.setattr(handlers, "decode_and_validate", lambda _: {"sub": "1", "role": "user"})

    await handlers.token_handler(
        message,
        CommandObject(prefix="/", command="token", mention=None, args=token),
    )

    assert await fake_redis.get("token:1001") == token
    assert message.answers[-1] == "JWT сохранён. Теперь можно отправлять запросы."


@pytest.mark.asyncio
async def test_text_handler_without_token_rejects(fake_redis, mocker, monkeypatch) -> None:
    message = FakeMessage(text="hello")
    delay_mock = mocker.patch.object(handlers.llm_request, "delay")

    monkeypatch.setattr(handlers, "get_redis", lambda: fake_redis)

    await handlers.text_handler(message)

    delay_mock.assert_not_called()
    assert message.answers[-1] == "Токен не найден. Сначала выполните /token <jwt>."


@pytest.mark.asyncio
async def test_text_handler_with_token_calls_celery(fake_redis, mocker, monkeypatch) -> None:
    message = FakeMessage(text="Расскажи про JWT")
    await fake_redis.set("token:1001", "valid-token")
    delay_mock = mocker.patch.object(handlers.llm_request, "delay")

    monkeypatch.setattr(handlers, "get_redis", lambda: fake_redis)
    monkeypatch.setattr(handlers, "decode_and_validate", lambda _: {"sub": "55", "role": "user"})

    await handlers.text_handler(message)

    delay_mock.assert_called_once_with(2002, "Расскажи про JWT")
    assert message.answers[-1].startswith("Запрос принят.")
