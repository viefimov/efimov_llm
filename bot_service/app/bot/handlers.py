from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from app.core.jwt import decode_and_validate
from app.infra.redis import get_redis
from app.tasks.llm_tasks import llm_request

router = Router()


def token_storage_key(tg_user_id: int) -> str:
    return f"token:{tg_user_id}"


@router.message(Command("start"))
async def start_handler(message: Message) -> None:
    await message.answer(
        "Отправьте команду /token <jwt>, затем можете присылать текст для LLM-консультации."
    )


@router.message(Command("token"))
async def token_handler(message: Message, command: CommandObject) -> None:
    if not command.args:
        await message.answer("Передайте JWT после команды: /token <jwt>.")
        return

    try:
        decode_and_validate(command.args)
    except ValueError:
        await message.answer("JWT не прошёл проверку. Получите новый токен в Auth Service.")
        return

    redis = get_redis()
    await redis.set(token_storage_key(message.from_user.id), command.args)
    await message.answer("JWT сохранён. Теперь можно отправлять запросы.")


@router.message()
async def text_handler(message: Message) -> None:
    if not message.text:
        await message.answer("Отправьте текстовый запрос.")
        return

    redis = get_redis()
    token = await redis.get(token_storage_key(message.from_user.id))
    if not token:
        await message.answer("Токен не найден. Сначала выполните /token <jwt>.")
        return

    try:
        payload = decode_and_validate(token)
    except ValueError:
        await redis.delete(token_storage_key(message.from_user.id))
        await message.answer("JWT недействителен. Повторно авторизуйтесь через Auth Service.")
        return

    llm_request.delay(message.chat.id, message.text)
    await message.answer(f"Запрос принят. user_id={payload['sub']}, role={payload.get('role', 'user')}.")
