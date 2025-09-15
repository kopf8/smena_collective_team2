from aiogram import F, Router, types
from aiogram.filters import or_f
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram3_calendar import SimpleCalendar, simple_cal_callback
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards import get_inline_keyboard
from bot.logger import logger
from constants import UserRole
from constants_kb.admin import (
    ADMIN_RESTAURANTS_MENU_TEXT,
    ADMIN_ROADMAPS_MENU_TEXT,
    ADMIN_TESTS_MENU_TEXT,
    ADMIN_USERS_MENU_TEXT,
    BACK_BUTTON,
    BACK_TO_MAIN_BUTTON,
    MAIN_MENU_TEXT,
)
from core.config import settings
from core.db import get_async_session
from crud.users import invitation_crud, users_crud
from services.admin_panel.keyboards import (
    ADMIN_USERS_MENU,
    EDIT_USER_KEYBOARD,
    GENERATE_INVITE_KEYBOARD,
    IS_ACTIVE_KEYBOARD,
    MAIN_MENU_ADMIN,
    RESTAURANTS_MENU,
    ROADMAPS_MENU,
    ROLE_SELECTION_KEYBOARD,
    TESTS_MENU,
)

from .keyboards import (
    get_users_list_invite_keyboard,
    get_users_list_keyboard,
)
from .utils import generate_unique_invite_code

admin_router = Router()


class StartState(StatesGroup):
    """Стартовый стэйт."""

    START = State()
    USERS = State()
    RESTAURANTS = State()
    ROADMAPS = State()
    TESTS = State()


class CreateUserStates(StatesGroup):
    """Стейты создания юзера."""

    FIRST_NAME = State()
    LAST_NAME = State()
    MIDDLE_NAME = State()
    ROLE = State()
    EMAIL = State()
    PHONE = State()
    TIMEZONE = State()
    ADDITIONAL_INFO = State()
    IS_ACTIVE = State()


class CreateInvationStates(StatesGroup):
    """Стейты создания приглашения."""

    INVATION_USER = State()
    INVATION_CODE = State()
    INVATION_EXPIRATION_DATE = State()


class UsersListStates(StatesGroup):
    """Стейты направления списка юзеров."""

    LIST = State()
    USER = State()
    USER_UPDATE = State()


@admin_router.callback_query(or_f(F.data == "open_admin_menu",
                                  F.data == "back_to_open_admin_menu",
                                  F.data == "cancel_to_main_menu"))
async def handle_admin_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    """Обрабатывает нажатие кнопки 'Меню админа'."""
    await state.set_state(StartState.START)
    await state.update_data(state_stack=[], current_menu='start')

    await callback.message.edit_text(MAIN_MENU_TEXT,
                                     reply_markup=MAIN_MENU_ADMIN)
    await callback.answer()


@admin_router.callback_query(F.data == 'admin_users')
async def users_main_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])
    state_stack.append(await state.get_state() or StartState.START.state)
    await state.update_data(
        state_stack=state_stack,
        current_menu='admin_users',
    )
    await state.set_state(StartState.USERS)
    await callback.message.edit_text(ADMIN_USERS_MENU_TEXT,
                                     reply_markup=ADMIN_USERS_MENU)
    await callback.answer()


@admin_router.callback_query(F.data == 'admin_restaurants')
async def restaurants_main_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])
    state_stack.append(await state.get_state() or StartState.START.state)
    await state.update_data(
        state_stack=state_stack,
        current_menu='admin_restaurants',
    )
    await state.set_state(StartState.RESTAURANTS)
    await callback.message.edit_text(ADMIN_RESTAURANTS_MENU_TEXT,
                                     reply_markup=RESTAURANTS_MENU)
    await callback.answer()


@admin_router.callback_query(F.data == 'admin_roadmaps')
async def roadmaps_main_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])
    state_stack.append(await state.get_state() or StartState.START.state)
    await state.update_data(
        state_stack=state_stack,
        current_menu='admin_roadmaps',
    )
    await state.set_state(StartState.ROADMAPS)
    await callback.message.edit_text(ADMIN_ROADMAPS_MENU_TEXT,
                                     reply_markup=ROADMAPS_MENU)
    await callback.answer()


@admin_router.callback_query(F.data == 'admin_tests')
async def tests_main_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])
    state_stack.append(await state.get_state() or StartState.START.state)
    await state.update_data(
        state_stack=state_stack,
        current_menu='admin_tests',
    )
    await state.set_state(StartState.TESTS)
    await callback.message.edit_text(ADMIN_TESTS_MENU_TEXT,
                                     reply_markup=TESTS_MENU)
    await callback.answer()


@admin_router.callback_query(F.data == 'back_to_admin_menu')
async def back_callback(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])

    if state_stack:
        previous_state = state_stack.pop()
        await state.set_state(previous_state)
        await state.update_data(state_stack=state_stack)

        if previous_state == StartState.START.state:
            text = 'Главное меню администратора:'
            keyboard = MAIN_MENU_ADMIN
            current_menu = 'main_menu'
        elif previous_state == StartState.USERS.state:
            text = 'Работа с пользователями:'
            keyboard = ADMIN_USERS_MENU
            current_menu = 'admin_users'
        elif previous_state == StartState.RESTAURANTS.state:
            text = 'Работа с ресторанами:'
            keyboard = RESTAURANTS_MENU
            current_menu = 'admin_restaurants'
        elif previous_state == StartState.ROADMAPS.state:
            text = 'Работа с дорожными картами:'
            keyboard = ROADMAPS_MENU
            current_menu = 'admin_roadmaps'
        elif previous_state == StartState.TESTS.state:
            text = 'Работа с тестами:'
            keyboard = TESTS_MENU
            current_menu = 'admin_tests'
        else:
            text = 'Главное меню администратора:'
            keyboard = MAIN_MENU_ADMIN
            current_menu = 'main_menu'
            await state.set_state(StartState.START)

        await state.update_data(current_menu=current_menu)
        await callback.message.edit_text(text, reply_markup=keyboard)
    else:
        await state.set_state(StartState.START)
        await state.update_data(current_menu='main_menu', state_stack=[])
        await callback.message.edit_text(
            'Главное меню администратора:',
            reply_markup=MAIN_MENU_ADMIN,
        )

    await callback.answer()


@admin_router.callback_query(F.data == 'cancel_admin_menu')
async def cancel_callback(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    await state.set_state(StartState.START)
    await state.update_data(state_stack=[], current_menu='main_menu')
    await callback.message.edit_text(
        'Главное меню администратора:',
        reply_markup=MAIN_MENU_ADMIN,
    )
    await callback.answer()


@admin_router.callback_query(F.data == 'users_list')
async def show_users_list(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    page = data.get('current_page', 0)
    per_page = 5

    async with get_async_session() as session:
        users = await users_crud.get_all_users(
            session,
            offset=page * per_page,
            limit=per_page,
        )
        total_users = await users_crud.get_users_count(session)

    keyboard = get_users_list_keyboard(users, page, total_users, per_page)

    state_stack = data.get('state_stack', [])
    state_stack.append(StartState.USERS.state)
    await state.update_data(
        state_stack=state_stack,
        current_menu='users_list',
        current_page=page,
    )
    await state.set_state(UsersListStates.LIST)

    await callback.message.edit_text(
        ('Выберите необходимого пользователя для изменения его профиля. \n \n'
         f'Список пользователей (страница {page + 1}):'),
        reply_markup=keyboard,
    )
    await callback.answer()


@admin_router.callback_query(
    F.data.startswith('prev_page_') | F.data.startswith('next_page_'),
)
async def handle_pagination(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    page = int(callback.data.split('_')[-1])
    per_page = 5

    async with get_async_session() as session:
        users = await users_crud.get_all_users(
            session,
            offset=page * per_page,
            limit=per_page)
        total_users = await users_crud.get_users_count(session)

    keyboard = get_users_list_keyboard(users, page, total_users, per_page)

    await state.update_data(current_page=page)
    await state.set_state(UsersListStates.LIST)

    await callback.message.edit_text(
        f'Список пользователей (страница {page + 1}):',
        reply_markup=keyboard,
    )
    await callback.answer()


@admin_router.callback_query(UsersListStates.LIST, F.data.startswith('user_'))
async def select_user(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    user_id = int(callback.data.split('_')[1])
    async with get_async_session() as session:
        user = await users_crud.get_user_by_id(user_id, session)

    data = await state.get_data()
    state_stack = data.get('state_stack', [])
    state_stack.append(UsersListStates.LIST.state)
    await state.update_data(
        state_stack=state_stack,
        current_menu='user_details',
        selected_user_id=user_id,
    )
    await state.set_state(UsersListStates.USER)

    await callback.message.edit_text(
        f'Пользователь: '
        f'{user.first_name} '
        f'{user.last_name or ""}\n'
        f'Выберите действие:',
        reply_markup=EDIT_USER_KEYBOARD,
    )
    await callback.answer()


@admin_router.callback_query(F.data == 'create_user')
async def start_create_user(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])
    state_stack.append(StartState.USERS.state)
    await state.update_data(
        state_stack=state_stack,
        current_menu='create_user',
    )
    await state.set_state(CreateUserStates.FIRST_NAME)

    await callback.message.edit_text(
        'Введите имя пользователя:',
        reply_markup=get_inline_keyboard(
            (BACK_BUTTON, 'back_to_previous'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
            sizes=(2,),
        ),
    )
    await callback.answer()


@admin_router.message(CreateUserStates.FIRST_NAME)
async def process_first_name(
    message: types.Message,
    state: FSMContext,
) -> None:
    await state.update_data(first_name=message.text)
    await state.set_state(CreateUserStates.LAST_NAME)
    await message.answer(
        'Введите фамилию пользователя (или пропустите, отправив "-"):',
        reply_markup=get_inline_keyboard(
            (BACK_BUTTON, 'back_to_previous'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
            sizes=(2,),
        ),
    )
    await message.delete()


@admin_router.message(CreateUserStates.LAST_NAME)
async def process_last_name(
    message: types.Message,
    state: FSMContext,
) -> None:
    last_name = message.text if message.text != '-' else None
    await state.update_data(last_name=last_name)
    await state.set_state(CreateUserStates.MIDDLE_NAME)
    await message.answer(
        'Введите отчество пользователя (или пропустите, отправив "-"):',
        reply_markup=get_inline_keyboard(
            (BACK_BUTTON, 'back_to_previous'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
            sizes=(2,),
        ),
    )
    await message.delete()


@admin_router.message(CreateUserStates.MIDDLE_NAME)
async def process_middle_name(
    message: types.Message,
    state: FSMContext,
) -> None:
    middle_name = message.text if message.text != '-' else None
    await state.update_data(middle_name=middle_name)
    await state.set_state(CreateUserStates.ROLE)
    await message.answer(
        'Выберите роль пользователя:',
        reply_markup=ROLE_SELECTION_KEYBOARD,
    )
    await message.delete()


@admin_router.message(CreateUserStates.ROLE)
async def process_role_selection(
    callback: types.CallbackQuery,
    state: FSMContext,
    callback_data: str = None,
) -> None:
    if callback_data:
        role = callback_data.split('_')[1]
        await state.update_data(
            role=UserRole.ADMIN if role == 'admin' else UserRole.INTERN,
        )
        await state.set_state(CreateUserStates.EMAIL)
        await callback.message.edit_text(
            'Введите email пользователя (или пропустите, отправив "-"):',
            reply_markup=get_inline_keyboard(
                (BACK_BUTTON, 'back_to_previous'),
                (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
                sizes=(2,),
            ),
        )
    else:
        await callback.message.answer(
            'Пожалуйста, выберите роль из предложенных.',
        )


@admin_router.callback_query(CreateUserStates.ROLE, F.data.startswith('role_'))
async def process_role_callback(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    await process_role_selection(callback, state, callback.data)
    await callback.answer()


@admin_router.message(CreateUserStates.EMAIL)
async def process_email(
    message: types.Message,
    state: FSMContext,
) -> None:
    email = message.text if message.text != '-' else None
    await state.update_data(email=email)
    await state.set_state(CreateUserStates.PHONE)
    await message.answer(
        'Введите телефон пользователя (или пропустите, отправив "-"):',
        reply_markup=get_inline_keyboard(
            (BACK_BUTTON, 'back_to_previous'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
            sizes=(2,),
        ),
    )
    await message.delete()


@admin_router.message(CreateUserStates.PHONE)
async def process_phone(
    message: types.Message,
    state: FSMContext,
) -> None:
    phone = message.text if message.text != '-' else None
    await state.update_data(phone=phone)
    await state.set_state(CreateUserStates.TIMEZONE)
    await message.answer(
        'Введите часовой пояс пользователя '
        '(например, UTC+3) (или пропустите, отправив "-"):',
        reply_markup=get_inline_keyboard(
            (BACK_BUTTON, 'back_to_previous'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
            sizes=(2,),
        ),
    )
    await message.delete()


@admin_router.message(CreateUserStates.TIMEZONE)
async def process_timezone(
    message: types.Message,
    state: FSMContext,
) -> None:
    timezone = message.text if message.text != '-' else None
    await state.update_data(timezone=timezone)
    await state.set_state(CreateUserStates.ADDITIONAL_INFO)
    await message.answer(
        'Введите дополнительную информацию (или пропустите, отправив "-"):',
        reply_markup=get_inline_keyboard(
            (BACK_BUTTON, 'back_to_previous'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
            sizes=(2,),
        ),
    )
    await message.delete()


@admin_router.message(CreateUserStates.ADDITIONAL_INFO)
async def process_additional_info(
    message: types.Message,
    state: FSMContext,
) -> None:
    additional_info = message.text if message.text != '-' else None
    await state.update_data(additional_info=additional_info)
    await state.set_state(CreateUserStates.IS_ACTIVE)
    await message.answer(
        'Выберите статус активности пользователя:',
        reply_markup=IS_ACTIVE_KEYBOARD,
    )
    await message.delete()


@admin_router.callback_query(
    CreateUserStates.IS_ACTIVE,
    F.data.startswith('active_'),
)
async def process_is_active(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    is_active = callback.data == 'active_true'
    data = await state.get_data()

    async with get_async_session() as session:
        await users_crud.create_user(
            session=session,
            telegram_id=897989,
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            middle_name=data.get('middle_name'),
            role=data.get('role'),
            email=data.get('email'),
            phone=data.get('phone'),
            timezone=data.get('timezone'),
            additional_info=data.get('additional_info'),
            is_active=is_active,
        )

    await state.set_state(StartState.USERS)
    await state.update_data(
        state_stack=data.get('state_stack', []),
        current_menu='admin_users',
    )

    await callback.message.edit_text(
        f'Пользователь {data.get("first_name")} создан!',
        reply_markup=ADMIN_USERS_MENU,
    )
    logger.info(f'Создан новый пользователь - {data.get("first_name")}'
                f'{data.get("last_name")}, роль - {data.get("role")}')
    await callback.answer()


@admin_router.callback_query(UsersListStates.USER, F.data.startswith('edit_'))
async def start_edit_user_field(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    field = callback.data.replace('edit_', '')
    field_map = {
        'first_name': 'Введите новое имя:',
        'last_name': 'Введите новую фамилию (или "-"):',
        'middle_name': 'Введите новое отчество (или "-"):',
        'role': 'Выберите новую роль:',
        'email': 'Введите новый email (или "-"):',
        'phone': 'Введите новый телефон (или "-"):',
        'timezone': 'Введите новый часовой пояс (или "-"):',
        'additional_info': 'Введите новую доп. информацию (или "-"):',
        'is_active': 'Выберите новый статус активности:',
    }

    await state.set_state(UsersListStates.USER_UPDATE)
    await state.update_data(edit_field=field)

    if field == 'role':
        keyboard = ROLE_SELECTION_KEYBOARD
    elif field == 'is_active':
        keyboard = IS_ACTIVE_KEYBOARD
    else:
        keyboard = get_inline_keyboard(
            (BACK_BUTTON, 'back_to_previous'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
            sizes=(2,),
        )

    await callback.message.edit_text(field_map[field], reply_markup=keyboard)
    await callback.answer()


@admin_router.message(UsersListStates.USER_UPDATE)
async def process_user_update(
    message: types.Message,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    field = data.get('edit_field')
    user_id = data.get('selected_user_id')

    value = message.text if message.text != '-' else None
    if field == 'role':
        await message.answer('Пожалуйста, выберите роль из предложенных.')
        return
    if field == 'is_active':
        await message.answer('Пожалуйста, выберите статус из предложенных.')
        return

    async with get_async_session() as session:
        await users_crud.update_user(user_id, session, **{field: value})

    await state.set_state(UsersListStates.USER)
    await message.answer(
        f'Поле {field} обновлено!',
        reply_markup=EDIT_USER_KEYBOARD,
    )
    logger.info(f'Поле {field} у пользователя с id {user_id} было изменено.')
    await message.delete()


@admin_router.callback_query(
    UsersListStates.USER_UPDATE,
    F.data.startswith('role_'),
)
async def process_update_role(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    role = callback.data.split('_')[1]
    data = await state.get_data()
    user_id = data.get('selected_user_id')

    async with get_async_session() as session:
        await users_crud.update_user(
            user_id,
            session,
            role=UserRole.ADMIN if role == 'admin' else UserRole.INTERN,
        )

    await state.set_state(UsersListStates.USER)
    await callback.message.edit_text(
        'Роль обновлена!',
        reply_markup=EDIT_USER_KEYBOARD,
    )
    logger.info(f'Роль у пользователя с id {user_id} было изменено на {role}.')
    await callback.answer()


@admin_router.callback_query(
    UsersListStates.USER_UPDATE,
    F.data.startswith('active_'),
)
async def process_update_is_active(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    is_active = callback.data == 'active_true'
    data = await state.get_data()
    user_id = data.get('selected_user_id')

    async with get_async_session() as session:
        await users_crud.update_user(user_id, session, is_active=is_active)

    await state.set_state(UsersListStates.USER)
    await callback.message.edit_text(
        'Статус активности обновлен!',
        reply_markup=EDIT_USER_KEYBOARD,
    )
    logger.info(f'У пользователя с id {user_id} было изменено на {is_active}.')
    await callback.answer()


@admin_router.callback_query(F.data == 'back_to_previous')
async def back_to_previous(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])

    if state_stack:
        previous_state = state_stack.pop()
        await state.set_state(previous_state)
        await state.update_data(state_stack=state_stack)

        if previous_state == StartState.USERS.state:
            text = 'Работа с пользователями:'
            keyboard = ADMIN_USERS_MENU
            current_menu = 'admin_users'
        elif previous_state == UsersListStates.LIST.state:
            page = data.get('current_page', 0)
            per_page = 5
            async with get_async_session() as session:
                users = await users_crud.get_all_users(
                    session,
                    offset=page * per_page,
                    limit=per_page,
                )
                total_users = await users_crud.get_users_count(session)
            text = f'Список пользователей (страница {page + 1}):'
            keyboard = get_users_list_keyboard(
                users,
                page,
                total_users,
                per_page,
            )
            current_menu = 'users_list'
        elif previous_state == UsersListStates.USER.state:
            user_id = data.get('selected_user_id')
            async with get_async_session() as session:
                user = await users_crud.get_user_by_id(user_id, session)
            text = (f'Пользователь: '
                    f'{user.first_name} '
                    f'{user.last_name or ""}\n'
                    f'Выберите действие:')
            keyboard = EDIT_USER_KEYBOARD
            current_menu = 'user_details'
        else:
            text = 'Работа с пользователями:'
            keyboard = ADMIN_USERS_MENU
            current_menu = 'admin_users'
            await state.set_state(StartState.USERS)

        await state.update_data(current_menu=current_menu)
        await callback.message.edit_text(text, reply_markup=keyboard)
    else:
        await state.set_state(StartState.USERS)
        await state.update_data(current_menu='admin_users', state_stack=[])
        await callback.message.edit_text(
            'Работа с пользователями:',
            reply_markup=ADMIN_USERS_MENU,
        )

    await callback.answer()


@admin_router.callback_query(F.data == 'back_to_users_menu')
async def back_to_users_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    state_stack = data.get('state_stack', [])

    if state_stack:
        previous_state = state_stack.pop()
        await state.set_state(previous_state)
        await state.update_data(
            state_stack=state_stack,
            current_menu='admin_users',
        )
        await callback.message.edit_text(
            'Работа с пользователями:',
            reply_markup=ADMIN_USERS_MENU,
        )
    else:
        await state.set_state(StartState.USERS)
        await state.update_data(current_menu='admin_users', state_stack=[])
        await callback.message.edit_text(
            'Работа с пользователями:',
            reply_markup=ADMIN_USERS_MENU,
        )

    await callback.answer()


@admin_router.callback_query(F.data == 'cancel_to_main_menu')
async def cancel_to_main_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    await state.set_state(StartState.START)
    await state.update_data(state_stack=[], current_menu='main_menu')
    await callback.message.edit_text(
        'Главное меню администратора:',
        reply_markup=MAIN_MENU_ADMIN,
    )
    await callback.answer()


@admin_router.callback_query(F.data == 'admin_invite_start')
async def create_invation(
    callback: types.CallbackQuery,
) -> None:
    await callback.message.answer(
        'Сгенерируйте идентификатор приглашения',
        reply_markup=GENERATE_INVITE_KEYBOARD,
    )
    await callback.message.delete()


@admin_router.callback_query(F.data == 'admin_generate_invite')
async def generate_invitation(
    callback: types.CallbackQuery,
    async_session: AsyncSession,
) -> None:
    inactive_users = await users_crud.get_inactive_interns(
        session=async_session,
    )
    if not inactive_users:
        await callback.answer('Стажеры не найдены')
        return

    text_message = 'Выберите пользователя для приглашения:\n'

    await callback.message.answer(
        text_message,
        reply_markup=get_users_list_invite_keyboard(
            inactive_users,
        ),
    )
    await callback.message.delete()


@admin_router.callback_query(F.data.startswith('select_user_'))
async def select_user_invite(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    await state.update_data(selected_user_id=callback.data.split('_')[2])
    invite_code = generate_unique_invite_code()
    await state.update_data(invite_code=invite_code)
    await state.set_state(CreateInvationStates.INVATION_CODE)
    calendar_markup = await SimpleCalendar().start_calendar()
    await callback.message.answer(
        'Выберите дату истечения приглашения:',
        reply_markup=calendar_markup,
    )
    await callback.message.delete()


@admin_router.callback_query(simple_cal_callback.filter())
async def process_calendar_invite(
    callback: types.CallbackQuery,
    callback_data: dict,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    selected, date = await SimpleCalendar().process_selection(callback,
                                                              callback_data)
    if selected:
        await state.update_data(invitation_expiration_date=date)
        data = await state.get_data()
        invite_code = data['invite_code']
        telegram_id = int(data['selected_user_id'])
        logger.info(f'ЗАПРОС В БАЗУ ПО ТЕЛЕГРАМ ID: {telegram_id}')
        intern = await users_crud.get_intern_by_telegram_id(
            telegram_id,
            async_session,
        )
        logger.info(f'ПОЛУЧЕН СТАЖЕР: {intern}  ')
        logger.info(
            f'СОЗДАНИЕ ПРИГЛАШЕНИЯ: {invite_code} для стажера {intern}')
        try:
            await invitation_crud.create_invitation(
                async_session,
                invitation=invite_code,
                intern_id=intern.id,
                expires_at=date,
                is_used=False,
            )
        except Exception as e:
            logger.error(f"Ошибка при создании Invitation: {e}")
            await callback.answer(f"Ошибка при создании приглашения: {e}")
        logger.info(f'ПРИГЛАШЕНИЕ СОЗДАНО: {invite_code} для стажера {intern}')
        await callback.message.answer(
            f"Ссылка на приглашение: <code>https://t.me/{settings.bot_name}?start={invite_code}</code>\n"
            f"Дата истечения: <b>{date.strftime('%d.%m.%Y')}</b>\n"
            f"ID пользователя: <b>{intern}</b>\n"
            "Приглашение успешно создано!",
            parse_mode="HTML",
        )
        await callback.bot.send_message(
            telegram_id,
            f"Ссылка на приглашение: https://t.me/{settings.bot_name}?start={invite_code}\n"
            f"Дата истечения: {date.strftime('%d.%m.%Y')}\n"
            "Перейдите по ссылке для активации аккаунта!",
        )
        await state.clear()
