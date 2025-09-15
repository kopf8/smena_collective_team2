from aiogram import Router, types
from aiogram.filters import CommandStart
from sqlalchemy.ext.asyncio import AsyncSession

from bot.auth import get_kbs_by_role
from bot.logger import logger
from crud.users import users_crud

base_router = Router()


@base_router.message(CommandStart(deep_link=True))
async def handle_start_with_deep_link(
    message: types.Message,
    async_session: AsyncSession,
) -> None:
    """Обрабатывает команду /start с deep link."""
    user_id = await users_crud.get_user_id_by_telegram_id(
        message.from_user.id,
        async_session,
    )
    intern_id = await users_crud.get_intern_id_by_user_id(
        user_id,
        async_session,
    )
    invite_code = message.text.split(maxsplit=1)[1]
    invitation = await users_crud.get_invitation_by_code(
        intern_id,
        invite_code,
        async_session,
    )
    if not invitation:
        await message.answer("❌ Ссылка недействительна или уже использована.")
        return
    if invitation.intern.user.telegram_id != message.from_user.id:
        await message.answer(
            "❌ Эта ссылка предназначена другому пользователю.")
        return
    invitation.intern.user.is_active = True
    invitation.is_used = True
    await async_session.commit()

    logger.info(f'Пользователь {invitation.intern.user.first_name} '
                f'{invitation.intern.user.last_name}, роль: '
                f'{invitation.intern.user.role} активировал аккаунт '
                'по ссылке-приглашению.')
    await message.answer("✅ Ваш аккаунт активирован! Добро пожаловать!")


@base_router.message(CommandStart())
async def handle_start(
    message: types.Message,
    async_session: AsyncSession,
) -> None:
    """Обрабатывает команду /start."""
    keyboard = await get_kbs_by_role(
            message.from_user.id,
            async_session,
        )
    if keyboard is None:
        await message.answer('⛔ У вас нет доступа.')
        await message.delete()
        return

    await message.answer(
        "👋 Добро пожаловать! Для работы с ботом перейдите в меню:",
        reply_markup=keyboard,
    )
    logger.info(f'Пользователь {message.from_user.first_name} '
                f'{message.from_user.last_name or ""} запустил бота '
                'командой старт.')
    await message.delete()
