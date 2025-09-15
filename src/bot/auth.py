from typing import Optional

from aiogram.types import ReplyKeyboardMarkup
from sqlalchemy.ext.asyncio import AsyncSession

from constants import UserRole
from crud.users import users_crud
from services.admin_panel.keyboards import OPEN_ADMIN_MENU
from services.managers.keyboards import MANAGER_MAIN_MENU_KB
from services.users.keyboards import INTERN_MAIN_MENU_KB

KEYBOARD_MAPPING = {
    UserRole.ADMIN: OPEN_ADMIN_MENU,
    UserRole.INTERN: INTERN_MAIN_MENU_KB,
    UserRole.MANAGER: MANAGER_MAIN_MENU_KB,
}


async def get_kbs_by_role(
    telegram_id: int,
    session: AsyncSession,
) -> Optional[ReplyKeyboardMarkup]:
    """Получение клавиатуры в зависимости от роли."""
    user = await users_crud.get_user_by_telegram_id(
        telegram_id,
        session,
    )
    if not user:
        return None
    return KEYBOARD_MAPPING.get(user.role)
