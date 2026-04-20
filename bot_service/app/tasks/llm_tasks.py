import asyncio

from aiogram import Bot

from app.core.config import get_settings
from app.infra.celery_app import celery_app
from app.services.openrouter_client import call_openrouter


async def _deliver_llm_response(tg_chat_id: int, prompt: str) -> str:
    settings = get_settings()
    bot = Bot(token=settings.telegram_bot_token)
    try:
        try:
            answer = await call_openrouter(prompt)
        except RuntimeError:
            answer = (
                "Не удалось получить ответ от LLM. "
                "Попробуйте повторить запрос позже."
            )
        await bot.send_message(chat_id=tg_chat_id, text=answer)
    finally:
        await bot.session.close()
    return answer


@celery_app.task(name="app.tasks.llm_tasks.llm_request")
def llm_request(tg_chat_id: int, prompt: str) -> str:
    return asyncio.run(_deliver_llm_response(tg_chat_id=tg_chat_id, prompt=prompt))
