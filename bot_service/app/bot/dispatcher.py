from aiogram import Bot, Dispatcher

from app.bot.handlers import router
from app.core.config import get_settings


def create_dispatcher() -> tuple[Bot, Dispatcher]:
    settings = get_settings()
    bot = Bot(token=settings.telegram_bot_token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    return bot, dispatcher
