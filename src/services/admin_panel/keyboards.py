from aiogram.types import InlineKeyboardMarkup

from bot.keyboards import get_inline_keyboard
from constants_kb.admin import (
    ACTIVE_USER_BUTTON,
    ADMIN_ROLE_BUTTON,
    BACK_BUTTON,
    BACK_TO_MAIN_BUTTON,
    CREATE_REST_BUTTON,
    CREATE_ROADMAP_BUTTON,
    CREATE_TEST_BUTTON,
    CREATE_USER_BUTTON,
    DEACTIVE_USER_BUTTON,
    INTERN_ROLE_BUTTON,
    MAIN_MENU_BUTTON,
    RESTAURANTS_BUTTON,
    RESTAURANTS_LIST_BUTTON,
    ROADMAPS_BUTTON,
    ROADMAPS_LIST_BUTTON,
    TESTS_BUTTON,
    TESTS_LIST_BUTTON,
    USERS_BUTTON,
    USERS_LIST_BUTTON,
)

OPEN_ADMIN_MENU = get_inline_keyboard(
    (MAIN_MENU_BUTTON, 'open_admin_menu'),
    placeholder='Админка',
    sizes=(1,),
)

MAIN_MENU_ADMIN = get_inline_keyboard(
    (USERS_BUTTON, 'admin_users'),
    (RESTAURANTS_BUTTON, 'admin_restaurants'),
    (ROADMAPS_BUTTON, 'admin_roadmaps'),
    (TESTS_BUTTON, 'admin_tests'),
    ('Пригласить пользователя', 'admin_invite_start'),
    placeholder='Вы находитесь на экране главного меню администратора',
    sizes=(2, 2, 1),
)

ADMIN_USERS_MENU = get_inline_keyboard(
    (USERS_LIST_BUTTON, 'users_list'),
    (CREATE_USER_BUTTON, 'create_user'),
    (BACK_BUTTON, 'back_to_admin_menu'),
    (BACK_TO_MAIN_BUTTON, 'cancel_admin_menu'),
    placeholder='Вы находитесь в меню пользователей',
    sizes=(2, 2),
)

RESTAURANTS_MENU = get_inline_keyboard(
    (RESTAURANTS_LIST_BUTTON, 'restaurants_list'),
    (CREATE_REST_BUTTON, 'create_restaurant'),
    (BACK_BUTTON, 'back_to_admin_menu'),
    (BACK_TO_MAIN_BUTTON, 'cancel_admin_menu'),
    placeholder='Вы находитесь в меню ресторанов',
    sizes=(2, 2),
)

ROADMAPS_MENU = get_inline_keyboard(
    (ROADMAPS_LIST_BUTTON, 'roadmaps_list'),
    (CREATE_ROADMAP_BUTTON, 'create_roadmap'),
    (BACK_BUTTON, 'back_to_admin_menu'),
    (BACK_TO_MAIN_BUTTON, 'cancel_admin_menu'),
    placeholder='Вы находитесь в меню дорожных карт',
    sizes=(2, 2),
)

TESTS_MENU = get_inline_keyboard(
    (TESTS_LIST_BUTTON, 'tests_list'),
    (CREATE_TEST_BUTTON, 'create_test'),
    (BACK_BUTTON, 'back_to_admin_menu'),
    (BACK_TO_MAIN_BUTTON, 'cancel_admin_menu'),
    placeholder='Вы находитесь в меню тестов',
    sizes=(2, 2),
)

ROLE_SELECTION_KEYBOARD = get_inline_keyboard(
    (ADMIN_ROLE_BUTTON, 'role_admin'),
    (INTERN_ROLE_BUTTON, 'role_intern'),
    (BACK_BUTTON, 'back_to_previous'),
    (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
    placeholder='Выберите роль пользователя',
    sizes=(2, 2),
)

IS_ACTIVE_KEYBOARD = get_inline_keyboard(
    (ACTIVE_USER_BUTTON, 'active_true'),
    (DEACTIVE_USER_BUTTON, 'active_false'),
    (BACK_BUTTON, 'back_to_previous'),
    (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
    placeholder='Выберите статус активности',
    sizes=(2, 2),
)


def get_users_list_keyboard(
    users: list,
    page: int = 0,
    total_users: int = 0,
    per_page: int = 5,
) -> InlineKeyboardMarkup:
    buttons = [
        (f"{user.first_name} "
         f"{user.last_name or ''}",
         f"user_{user.id}") for user in users
    ]
    navigation_buttons = []
    if page > 0:
        navigation_buttons.append(('⬅️ Назад', f'prev_page_{page-1}'))
    if (page + 1) * per_page < total_users:
        navigation_buttons.append(('Вперед ➡️', f'next_page_{page+1}'))
    buttons.extend(navigation_buttons)
    buttons.extend(
        [
            (BACK_BUTTON, 'back_to_users_menu'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1,) * len(users) + (2,),
        placeholder='Выберите пользователя',
    )


EDIT_USER_KEYBOARD = get_inline_keyboard(
    ('Изменить имя', 'edit_first_name'),
    ('Изменить фамилию', 'edit_last_name'),
    ('Изменить отчество', 'edit_middle_name'),
    ('Изменить роль', 'edit_role'),
    ('Изменить email', 'edit_email'),
    ('Изменить телефон', 'edit_phone'),
    ('Изменить часовой пояс', 'edit_timezone'),
    ('Изменить доп. информацию', 'edit_additional_info'),
    ('Изменить статус', 'edit_is_active'),
    (BACK_BUTTON, 'back_to_users_list'),
    (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
    sizes=(2, 2, 2, 2, 2, 1),
)


GENERATE_INVITE_KEYBOARD = get_inline_keyboard(
    ('Сгенерировать ссылку для стажера', 'admin_generate_invite'),
    (BACK_BUTTON, 'back_to_open_admin_menu'),
    (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
    sizes=(1, 2),
)


def get_users_list_invite_keyboard(
    users: list,
) -> InlineKeyboardMarkup:
    len_users = len(users)
    buttons = [
        (f'{user[0]} {user[1]}', f'select_user_{user[2]}')
        for user in users
    ]

    buttons.extend(
        [
            (BACK_BUTTON, 'back_to_open_admin_menu'),
            (BACK_TO_MAIN_BUTTON, 'cancel_to_main_menu'),
        ],
    )
    return get_inline_keyboard(*buttons,
                               sizes=(1,) * len_users + (2,),
                               placeholder='Выберите пользователя')
