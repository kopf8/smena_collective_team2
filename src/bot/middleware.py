from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.dispatcher.event.bases import CancelHandler
from aiogram.types import CallbackQuery, Message, TelegramObject
from sqlalchemy import select
from sqlalchemy.exc import NoResultFound

from core.db import get_async_session
from services.users.models import User


class RoleMiddleware(BaseMiddleware):
    """Middleware для проверки наличия и активности пользователя."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Any],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        """Проверяет наличие пользователя и его активность."""
        async with get_async_session() as session:
            stmt = select(User).where(
                User.telegram_id == event.from_user.id,
            )
            try:
                result = await session.execute(stmt)
                user = result.scalar_one()
            except NoResultFound:
                await event.answer('⛔ Вы не зарегистрированы в системе.')
                raise CancelHandler

            if not user.is_active:
                if (
                    isinstance(event, Message)
                    and event.text
                    and event.text.startswith("/start ")
                    and len(event.text.split(maxsplit=1)) > 1
                ):
                    pass
                else:
                    await event.answer('⛔ Ваш аккаунт заблокирован.')
                    raise CancelHandler

            data['user'] = user
            data['role'] = user.role
        return await handler(event, data)


class DatabaseMiddleware(BaseMiddleware):
    """Middleware для внедрения асинхронной сессии базы данных в хендлы."""

    async def __call__(
            self,
            handler: Callable[[CallbackQuery, Dict[str, Any]], Awaitable[Any]],
            event: CallbackQuery,
            data: Dict[str, Any],
    ) -> Any:
        """Вызов."""
        async with get_async_session() as session:
            data['async_session'] = session
            return await handler(event, data)
