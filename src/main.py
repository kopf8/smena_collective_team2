import os
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from core.logging_config import LOGGING_CONFIG

os.environ['ADMIN_USER_MODEL'] = 'Admin'
os.environ['ADMIN_USER_MODEL_USERNAME_FIELD'] = 'username'
os.environ['ADMIN_SECRET_KEY'] = 'secret'

import uvicorn
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.dispatcher.event.bases import CancelHandler
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Update
from fastadmin import fastapi_app as admin_app
from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import Response

from bot.handlers import base_router
from bot.logger import logger
from bot.middleware import DatabaseMiddleware, RoleMiddleware
from core.config import settings
from core.init_db import create_first_superuser
from core.logging_config import setup_logging
from services.admin_panel.handlers import admin_router
from services.managers.handlers import manager_router
from services.quizzes.handlers import router_quizzes
from services.users.handlers import router_intern

setup_logging()


bot = Bot(
    token=settings.token,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML,
    ),
)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
dp.include_routers(
    base_router,
    admin_router,
    manager_router,
    router_intern,
    router_quizzes,
)
dp.message.middleware(RoleMiddleware())
dp.message.middleware(DatabaseMiddleware())
dp.callback_query.middleware(RoleMiddleware())
dp.callback_query.middleware(DatabaseMiddleware())


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, Any]:
    """Управляет жизненным циклом приложения."""
    webhook_url = f'{settings.webhook_host}{settings.webhook_path}'
    await bot.set_webhook(
        url=webhook_url,
        allowed_updates=dp.resolve_used_update_types(),
        drop_pending_updates=True,
    )
    await create_first_superuser()

    yield

    await bot.delete_webhook()
    await bot.session.close()


app = FastAPI(lifespan=lifespan)
app.mount('/admin', admin_app)


@app.post('/webhook')
async def webhook(request: Request) -> Response:
    """Обрабатывает входящие обновления от Telegram."""
    try:
        update = Update.model_validate(await request.json(),
                                       context={'bot': bot})
        await dp.feed_update(bot, update)
        return Response(status_code=200)
    except CancelHandler:
        return Response(status_code=200)


if __name__ == '__main__':
    logger.info('Запуск сервера')
    uvicorn.run(
        app,
        host=settings.web_server_host,
        port=settings.web_server_port,
        log_config=LOGGING_CONFIG,
        forwarded_allow_ips='*',
    )
