from datetime import datetime

from aiogram import F, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.logger import logger
from constants import RoadmapStatus
from core.db import AsyncSessionLocal
from crud.base import CRUDBase
from crud.managers import manager_crud
from crud.roadmaps import roadmaps_crud
from crud.users import internroadmap_crud, users_crud
from services.quizzes.models import Test
from services.roadmaps.models import Roadmap
from services.users.models import Intern, RoadmapIntern, User

from .keyboards import (
    BACK_AND_DOWN,
    GET_ROADMAP_FOR_INTERN_CONFIRM_KB,
    #ALL_ROADMAPS_LIST_KB,
    #EDIT_CREATE_ROADMAP_KB,
    MANAGER_MAIN_MENU_KB,
    MANAGER_ROADMAP_EDIT_SELECTION_KB,
    #ROADMAP_KB,
    MENU_MANAGER_FOR_INFO_TEST_BLOCK,
    MENU_MANAGER_FOR_INFO_TEST_UNBLOCK,
    MENU_MANAGER_HANDLING_TEST_KB,
    MENU_MANAGER_KB,
    # MENU_MANAGER_CASE_INTERN,
    MENU_MANAGER_ROADMAP_EDIT_KB,
    MENU_ROADMAPS_KB,
    get_abort_intern_confirm_keyboard,
    get_abort_intern_keyboard,
    get_invite_intern_confirm_keyboard,
    get_invite_intern_keyboard,
    get_roadmap_current_edit,
    get_roadmap_info_keyboard_edit_abort,
    get_roadmaps_list_keyboard,
    get_users_list_keyboard,
    get_users_list_roadmap_keyboard,
    manager_roadmap_status_selection_keyboard,
)

manager_router = Router()


class TestStates(StatesGroup):
    """Состояния для работы с тестами."""

    NAME = State()
    QUESTION = State()
    IS_ACTIVE = State()
    CHECKPOINT = State()
    TEST_ID = State()


class InternStates(StatesGroup):
    """Состояния для работы с стажерами."""

    INTERN_ID = State()
    MESSAGE = State()
    WAITING_REASON = State()


class RoadmapStates(StatesGroup):
    """Состояния для работы с дорожными картами."""

    ROADMAP_ID = State()
    NAME = State()
    USER_ID = State()
    STATUS = State()
    IS_ACTIVE = State()
    UPDATE = State()


@manager_router.message(Command('manager'))
async def manager_main_menu(message: types.Message) -> None:
    await message.answer(
        'Вы находитесь в главном меню менеджера',
        reply_markup=MANAGER_MAIN_MENU_KB,
    )
    await message.delete()


@manager_router.callback_query(F.data == 'manager_menu')
async def manager_menu(callback: types.CallbackQuery) -> None:
    await callback.message.answer(
        'Вы перешли в меню менеджера',
        reply_markup=MENU_MANAGER_KB,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data == 'manager_back_main_menu')
async def manager_back_main_menu(callback: types.CallbackQuery) -> None:
    await callback.message.answer(
        'Вы перешли в главное меню менеджера',
        reply_markup=MANAGER_MAIN_MENU_KB,
)
    await callback.message.delete()


@manager_router.callback_query(F.data == 'cancel_to_menu_manager')
async def manager_cancel_menu_manager(callback: types.CallbackQuery) -> None:
    await callback.message.answer(
        'Вы перешли в главное меню менеджера',
        reply_markup=MENU_MANAGER_KB,
)
    await callback.message.delete()


# Стажеры
@manager_router.callback_query(F.data == 'my_interns_menu')
async def my_interns(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:

    user_telegram_id = callback.from_user.id

    users = await manager_crud.get_list_user_for_manager(
        user_telegram_id, async_session)
    # total_users,page, per_page #TODO сделать пагинацию
    keyboard = get_users_list_keyboard(users, 0, 5)

    await callback.message.answer(
        'Вы перешли в меню Мои стажеры',
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data == 'on_previosl_menu')
async def manager_back_menu_interns(callback: types.CallbackQuery) -> None:
    await callback.message.answer(
        'Вы перешли в меню менеджера',
        reply_markup=MENU_MANAGER_KB)
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('list_intern_'))
async def show_intern_info(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    intern_id = int(callback.data.split('_')[-1])

    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()
    if not intern:
        await callback.answer('Стажер не найден')
        return

    message_text = (
        f'Информация о стажере:\n\n'
        f'Имя: {intern.first_name} {intern.last_name}\n'
        f'Email: {intern.email}\n'
        f'Telegram ID: {intern.telegram_id}\n'
        f'Дата регистрации: {intern.created_at.strftime("%d.%m.%Y")}'
    )

    keyboard_abort = get_abort_intern_keyboard(intern)
    keyboard_invite = get_invite_intern_keyboard(intern)

    if intern.is_active:
        await callback.message.edit_text(
            text=message_text,
            reply_markup=keyboard_abort,
        )
        await callback.answer()
    else:
        await callback.message.edit_text(
            text=message_text,
            reply_markup=keyboard_invite,
        )
        await callback.answer()


@manager_router.callback_query(F.data == 'manager_back_interns_menu')
async def manager_all_menu_interns(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    user_telegram_id = callback.from_user.id
    # async with get_async_session() as session:

    users = await manager_crud.get_list_user_for_manager(
        user_telegram_id, async_session)
    # total_users,page, per_page #TODO сделать пагинацию
    keyboard = get_users_list_keyboard(users, 0, 5 )

    await callback.message.answer(
        'Вы перешли в меню Мои стажеры',
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('confirm_abort_internship_'))
async def start_abort_internship_process(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
    state: FSMContext,
) -> None:
    """Начинаем процесс отмены стажировки - запрашиваем причину."""
    intern_id = int(callback.data.split('_')[-1])
    await state.update_data(intern_id=intern_id)
    await state.set_state(InternStates.WAITING_REASON)

    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()

    if not intern:
        await callback.answer('Стажер не найден')
        return

    await callback.message.answer(
        f'Введите причину отмены стажировки для стажера:\n'
        f'{intern.first_name} {intern.last_name}\n',
    )
    await callback.message.delete()


@manager_router.message(InternStates.WAITING_REASON)
async def confirm_abort_internship(
    message: types.Message,
    async_session: AsyncSession,
    state: FSMContext,
) -> None:
    """Получаем причину и показываем подтверждение."""
    data = await state.get_data()
    intern_id = data['intern_id']
    reason = message.text

    await state.update_data(message=reason)

    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()

    if not intern:
        await message.answer('Стажер не найден')
        return

    keyboard = get_abort_intern_confirm_keyboard(intern)

    message_text = (
        f'Подтверждаете прекращение стажировки?\n\n'
        f'Стажер:\n'
        f'Имя: {intern.first_name} {intern.last_name}\n'
        f'Email: {intern.email}\n'
        f'Telegram ID: {intern.telegram_id}\n\n'
        f'Причина: {reason}'
    )

    await message.answer(
        text=message_text,
        reply_markup=keyboard,
    )

    await state.set_state(None)
    logger.info(f'Менеджер {message.from_user.first_name} '
                f'{message.from_user.last_name} прекратил стажировку для '
                f'{intern.first_name} {intern.last_name}. Причина: {reason}')
    await message.delete()


@manager_router.callback_query(F.data == 'manager_back_menu_info_untern')
async def manager_back_menu_info_untern(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    intern_id = data['intern_id']
    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()
    # total_users,page, per_page #TODO сделать пагинацию
    keyboard = get_abort_intern_keyboard(intern)
    message_text = (
        f'Информация о стажере:\n\n'
        f'Имя: {intern.first_name} {intern.last_name}\n'
        f'Email: {intern.email}\n'
        f'Telegram ID: {intern.telegram_id}\n'
        f'Дата регистрации: {intern.created_at.strftime("%d.%m.%Y")}'
    )
    await callback.message.answer(
        text=message_text,
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('internship_abort_'))
async def show_abort_intern_confirm(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
    state: FSMContext,
) -> None:
    intern_id = int(callback.data.split('_')[-1])
    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()

    if not intern:
        await callback.answer('Стажер не найден')
        return

    intern_roadmap = (await async_session.execute(
        select(RoadmapIntern).join(Intern).where(
            Intern.user_id == intern_id,
        ),
    )).scalar()
    if not intern_roadmap:
        await callback.answer('Roadmap для стажера не найден')
        return

    await users_crud.update_user(
        intern_id,
        async_session,
        is_active=False,
    )

    data = await state.get_data()
    reason_canceled = data.get('message')

    await internroadmap_crud.update_roadmapinter(
        intern_roadmap.id,
        async_session,
        reason_canceled=reason_canceled,
        canceled_roadmap=datetime.now(),
    )

    message_text = (
        f'Стажер:\n\n'
        f'Имя: {intern.first_name} {intern.last_name}\n'
        f'Email: {intern.email}\n'
        f'Telegram ID: {intern.telegram_id}\n\n'
        f'Заблокирован\n'
        f'Причина: {reason_canceled}'
    )

    await callback.answer(message_text, show_alert=True)
    logger.info(f'{message_text}')
    await callback.message.edit_text(
        'Вы перешли в меню менеджера',
        reply_markup=MANAGER_MAIN_MENU_KB,
    )


@manager_router.callback_query(F.data.startswith('confirm_invite_internship_'))
async def show_invite_intern_info(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    intern_id = int(callback.data.split('_')[-1])
    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()
    if not intern:
        await callback.answer('Стажер не найден')
        return

    keyboard = get_invite_intern_confirm_keyboard(intern)

    message_text = (
        f'Подтвердаете отправку приглашения?\n\n'
        f'Стажер:\n'
        f'Имя: {intern.first_name} {intern.last_name}\n'
        f'Email: {intern.email}\n'
        f'Telegram ID: {intern.telegram_id}\n\n'
    )

    await callback.message.edit_text(
            text=message_text,
            reply_markup=keyboard,
        )


#TODO  нужно сделать отправку приглашения + {is_active: True}
@manager_router.callback_query(F.data.startswith('internship_invite_'))
async def show_invite_intern_confirm(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
    ) -> None:
    intern_id = int(callback.data.split('_')[-1])
    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()
    if not intern:
        await callback.answer('Стажер не найден')
        return

    message_text = (
        f'Cтажеру:\n\n'
        f'Имя: {intern.first_name} {intern.last_name}\n'
        f'Email: {intern.email}\n'
        f'Telegram ID: {intern.telegram_id}\n\n'
        f'Отправлено приглашение'
    )

    await callback.answer(message_text, show_alert=True)
    logger.info(f'{message_text}')
    await callback.message.edit_text(
        'Вы перешли в меню менеджера',  # text=message_text,
        reply_markup=MANAGER_MAIN_MENU_KB,
    )


# Роадмапы
@manager_router.callback_query(F.data == 'manage_roadmaps')
async def manage_roadmaps(callback: types.CallbackQuery) -> None:
    await callback.message.answer(
        'Вы перешли в меню управления дорожными картами',
        reply_markup=MENU_ROADMAPS_KB,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data == 'roadmaps_list')
async def list_roadmaps(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:

    roadmaps = (await async_session.execute(
        select(Roadmap))).scalars().all()
    keyboard = get_roadmaps_list_keyboard(roadmaps, 0, 5)

    if not roadmaps:
        await callback.answer(
            'Ни одной дорожной карты не найдено', show_alert=True)
        return

    await callback.message.answer(
        'Вы перешли в меню списка всех дорожных карт',
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data == 'back_manage_roadmaps')
async def back_manage_roadmaps(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    await callback.message.answer(
        'Вы перешли в меню управления дорожными картами',
        reply_markup=MENU_ROADMAPS_KB,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('current_roadmaps_'))
async def get_roadmap(
        callback: types.CallbackQuery,
        state: FSMContext,
        async_session: AsyncSession,
) -> None:
    roadmap_id = int(callback.data.split('_')[-1])
    await state.set_state(RoadmapStates.ROADMAP_ID)
    await state.update_data(roadmap_id=roadmap_id)
    db_obj = await async_session.execute(
        select(Roadmap).where(Roadmap.id == roadmap_id),
    )
    roadmap = db_obj.scalars().first()

    if not roadmap:
        await callback.answer('Дорожная карта не найдена', show_alert=True)
        return

    keyboard = get_roadmap_info_keyboard_edit_abort(roadmap)

    message_text = (
        f'Наименование: {roadmap.name}\n\n'
        f'{"Дорожная карта активна" if roadmap.status else "Дорожная карта заблокирована"}\n' # noqa: E501
    )

    await callback.message.answer(
        text=message_text,
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data == 'back_roadmaps_list')
async def back_list_roadmaps(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:

    roadmaps = (await async_session.execute(
        select(Roadmap))).scalars().all()
    keyboard = get_roadmaps_list_keyboard(roadmaps, 0, 5)

    if not roadmaps:
        await callback.answer(
            'Ни одной дорожной карты не найдено', show_alert=True)
        return

    await callback.message.answer(
        'Вы перешли в меню списка всех дорожных карт',
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data == 'roadmap_abort')
async def manager_start_edit_roadmap_field_status(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    data = await state.get_data()
    roadmap_id = data.get('roadmap_id')

    await roadmaps_crud.update_roadmap(
        roadmap_id,
        async_session,
        **{'is_active': False},
    )

    await callback.message.answer(
        'Дорожная карта блокирована!',
        reply_markup=MANAGER_MAIN_MENU_KB,
    )
    logger.info(f'Дорожная карта с id: {roadmap_id} заблокирована')
    await callback.message.delete()


@manager_router.callback_query(
    F.data == 'menu_manager_for_interns_add_roadmap',
)
async def menu_manager_for_interns_add_roadmap(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    user_telegram_id = callback.from_user.id

    users = await manager_crud.get_list_user_for_manager(
        user_telegram_id, async_session)
    # total_users,page, per_page #TODO сделать пагинацию
    keyboard = get_users_list_roadmap_keyboard(users, 0, 5)

    await callback.message.answer(
        'Меню назначения Стажеру дорожной карты',
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data == 'back_current_roadmaps')
async def get_roadmap(
        callback: types.CallbackQuery,
        state: FSMContext,
        async_session: AsyncSession,
) -> None:
    data = await state.get_data()
    roadmap_id = data.get('roadmap_id')
    db_obj = await async_session.execute(
        select(Roadmap).where(Roadmap.id == roadmap_id),
    )
    roadmap = db_obj.scalars().first()

    if not roadmap:
        await callback.answer('Дорожная карта не найдена', show_alert=True)
        return

    keyboard = get_roadmap_info_keyboard_edit_abort(roadmap)

    message_text = (
        f'Наименование: {roadmap.name}\n\n'
        f'{"Дорожная карта активна" if roadmap.status else "Дорожная карта заблокирована"}\n' # noqa: E501
    )

    await callback.message.answer(
        text=message_text,
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('add_rdmap_intern_'))
async def menu_manager_for_interns_add_roadmap(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    roadmap_id = data.get('roadmap_id')
    intern_id = int(callback.data.split('_')[-1])
    await state.set_state(InternStates.INTERN_ID)
    await state.update_data(intern_id=intern_id)
    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()
    roadmap = (await async_session.execute(select(Roadmap).where(
        Roadmap.id == roadmap_id,
    ))).scalar()
    if not intern:
        await callback.answer('Стажер не найден')
        return

    message_text = (
        f'Подтвердите назначение cтажеру\n'
        f'{intern.first_name} {intern.last_name}\n'
        f'Дорожной карты: {roadmap.name}\n'
    )

    await callback.message.answer(
            text=message_text,
            reply_markup=GET_ROADMAP_FOR_INTERN_CONFIRM_KB,
        )
    await callback.message.delete()


@manager_router.callback_query(
    F.data == 'back_menu_manager_for_interns_add_roadmap',
)
async def back_menu_manager_for_interns_add_roadmap(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    user_telegram_id = callback.from_user.id

    users = await manager_crud.get_list_user_for_manager(
        user_telegram_id, async_session)
    # total_users,page, per_page #TODO сделать пагинацию
    keyboard = get_users_list_roadmap_keyboard(users, 0, 5)

    await callback.message.answer(
        'Меню назначения Стажеру дорожной карты',
        reply_markup=keyboard,
    )
    await callback.message.delete()
#back


@manager_router.callback_query(F.data == 'assign_roadmap')
async def menu_manager_for_interns_add_roadmap(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    roadmap_id = data.get('roadmap_id')
    intern_id = data.get('intern_id')
    intern = (await async_session.execute(select(User).where(
        User.id == intern_id,
    ))).scalar()
    intern_manager = (await async_session.execute(
        select(Intern.id).where(Intern.user_id == intern_id),
    )).scalar()
    roadmap = (await async_session.execute(select(Roadmap).where(
        Roadmap.id == roadmap_id,
    ))).scalar()

    message_text = (
        f'Стажеру\n'
        f'{intern.first_name} {intern.last_name}\n'
        f'Назначена дорожная карта:\n'
        f'{roadmap.name}\n'
    )
    await CRUDBase(RoadmapIntern).create(
        {'roadmap_id': roadmap_id,
         'intern_id': intern_manager,
         'start_roadmap': datetime.now()},
        async_session,
    )

    await callback.answer(message_text, show_alert=True)
    logger.info(f'{message_text}')
    await callback.message.edit_text(
        'Вы перешли в меню менеджера',
        reply_markup=MANAGER_MAIN_MENU_KB,
    )


@manager_router.callback_query(F.data.startswith('roadmap_edit_'))
async def edit_or_create_roadmap(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    roadmap_id = int(callback.data.split('_')[-1])
    db_obj = await async_session.execute(
        select(Roadmap).where(Roadmap.id == roadmap_id),
    )
    roadmap = db_obj.scalars().first()

    if not roadmap:
        await callback.answer('Дорожная карта не найдена', show_alert=True)
        return

    keyboard = get_roadmap_current_edit(roadmap)

    message_text = (
        f'Наименование: {roadmap.name}\n\n'
        f'{"Дорожная карта активна" if roadmap.status else "Дорожная карта заблокирована"}\n' # noqa: E501
    )

    await callback.message.answer(
        text=message_text,
        reply_markup=keyboard,
    )
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('edit_current_roadmap_'))
async def manager_edit_current_roadmap(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    roadmap_id = int(callback.data.split('_')[-1])

    db_obj = await async_session.execute(
        select(Roadmap).where(Roadmap.id == roadmap_id),
    )
    roadmap = db_obj.scalars().first()

    if not roadmap:
        await callback.answer('Дорожная карта не найдена', show_alert=True)
        return

    message_text = (
        f'Наименование: {roadmap.name}\n\n'
        f'{"Дорожная карта активна" if roadmap.status else "Дорожная карта заблокирована"}\n\n' # noqa: E501
        f'Выберите действие'
    )

    await callback.message.answer(
        text=message_text,
        reply_markup=MENU_MANAGER_ROADMAP_EDIT_KB,
    )
    logger.info(f'{message_text}')
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('edit_'))
async def manager_start_edit_roadmap_field(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    field = callback.data.split('_')[-1]
    field_map = {
        'name': 'Введите новое имя:',
        'status': 'Выберите нужный статус:',
    }

    await state.set_state(RoadmapStates.UPDATE)
    await state.update_data(edit_field=field)

    list_status = [status_db.value for status_db in RoadmapStatus]
    if field == 'status':
        keyboard = manager_roadmap_status_selection_keyboard(list_status)
    else:
        keyboard = BACK_AND_DOWN

    await callback.message.answer(field_map[field], reply_markup=keyboard)
    await callback.message.delete()


@manager_router.message(RoadmapStates.UPDATE)
async def manager_start_edit_roadmap_field_name(
    message: types.Message,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    data = await state.get_data()
    field = data.get('edit_field')
    roadmap_id = data.get('roadmap_id')

    value = message.text if message.text != '-' else None

    await roadmaps_crud.update_roadmap(
        roadmap_id,
        async_session,
        **{field: value},
    )

    await message.answer(
        f'Поле {field} обновлено!',
        reply_markup=MANAGER_ROADMAP_EDIT_SELECTION_KB,
    )
    logger.info(f'У дорожной карты с id {roadmap_id} обновлено поле {field}.')
    await message.delete()


@manager_router.callback_query(F.data.startswith('current_change_roadmap_'))
async def manager_start_edit_roadmap_field_status(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    status = callback.data.split('_')[-1]
    data = await state.get_data()
    roadmap_id = data.get('roadmap_id')
    field = data.get('edit_field')

    await roadmaps_crud.update_roadmap(
        roadmap_id,
        async_session,
        **{field: status},
    )

    await callback.message.answer(
        'Статус дорожной карты обновлен!',
        reply_markup=MANAGER_ROADMAP_EDIT_SELECTION_KB,
    )
    logger.info(f'У ДК с id {roadmap_id} обновлен статус на {status}')
    await callback.message.delete()


@manager_router.callback_query(F.data.startswith('roadmap_create_new_name_'))
async def manager_start_edit_roadmap_field_status(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    message_text = (
        'Будет новый функционал'
        'Для создания новой дорожной карты'
        'на безе существующей дорожной карты'
    )

    await callback.answer(message_text, show_alert=True)
    await callback.message.edit_text(
        'Вы перешли в меню менеджера',
        reply_markup=MANAGER_MAIN_MENU_KB,
    )


# Тесты
@manager_router.callback_query(F.data == 'manage_tests')
async def manage_tests(callback: types.CallbackQuery) -> None:
    await callback.message.answer(
        'Вы перешли в меню управления тестами',
        reply_markup=MENU_MANAGER_HANDLING_TEST_KB,
    )
    await callback.message.delete()


# @manager_router.callback_query(F.data == 'button_tests_list')
# async def manage_tests(
#     callback: types.CallbackQuery,
#     async_session: AsyncSession,
# ) -> None:
#     tests = await tests_crud.get_all_tests(async_session)
#     keyboard = get_tests_list_keyboard(tests)

#     await callback.message.answer(
#         'Вы перешли в меню списка всех тестов',
#         reply_markup=MENU_MANAGER_CASE_TEST_KB,
#     )
#     await callback.message.delete()


@manager_router.callback_query(F.data.startswith('list_test_'))
async def get_info_test(
        callback: types.CallbackQuery,
) -> None:
    test_id = int(callback.data.split('_')[1])
    async with AsyncSessionLocal() as session:
        db_obj = await session.execute(
            select(Test).where(Test.id == test_id),
        )
    test = db_obj.scalars().first()

    if not test:
        await callback.answer('Тест не найден', show_alert=True)
        return

    message_text = (
        f'Информация о тесте:\n\n'
        f'наименоване: {test.name}\n'
        f'Описание: {test.description}\n'
        f'Статус: {"Активный" if test.is_active else "Неактивный"}\n'
    )

    if test.is_active:
        await callback.message.edit_text(
            text=message_text,
            reply_markup=MENU_MANAGER_FOR_INFO_TEST_BLOCK,
        )
    else:
        await callback.message.edit_text(
            text=message_text,
            reply_markup=MENU_MANAGER_FOR_INFO_TEST_UNBLOCK,
        )

    await callback.message.delete()
