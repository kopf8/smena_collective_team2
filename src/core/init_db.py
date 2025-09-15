from __future__ import annotations

from passlib.context import CryptContext
from sqlalchemy import select

from bot.logger import logger
from core.config import settings
from core.db import AsyncSessionLocal, Base, engine
from services.users.models import Admin, User

pwd_context = CryptContext(
    schemes=['bcrypt'],
    deprecated='auto',
    bcrypt__rounds=12,
)


async def create_first_superuser() -> None:
    """Create a superuser."""
    async with AsyncSessionLocal() as s:
        # Проверяем, существует ли уже пользователь с таким telegram_id
        result = await s.execute(
            select(User).where(
                User.telegram_id == settings.first_superuser_telegram_id),
        )
        if result.scalar_one_or_none():
            logger.info("Пользователь с таким Telegram ID уже существует")
            return

        user = User(
            first_name=settings.first_superuser_first_name,
            last_name=settings.first_superuser_last_name,
            middle_name=settings.first_superuser_middle_name,
            telegram_id=settings.first_superuser_telegram_id,
            role=settings.first_superuser_role,
            email=settings.first_superuser_email,
            phone=settings.first_superuser_phone,
            additional_info=settings.first_superuser_additional_info,
            timezone=settings.first_superuser_timezone,
        )
        admin = Admin(
            password=pwd_context.hash(
                settings.first_superuser_password,
                ),
            user=user,
        )
        s.add(admin)
        logger.info(f'Создан первый суперюзер: {user.first_name} '
                    f'{user.last_name} ID: {user.telegram_id}')
        await s.commit()


async def init_db() -> None:
    async with engine.begin() as c:
        await c.run_sync(Base.metadata.drop_all)
        await c.run_sync(Base.metadata.create_all)
