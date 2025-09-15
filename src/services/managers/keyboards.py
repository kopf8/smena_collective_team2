from aiogram.utils.keyboard import InlineKeyboardMarkup

from bot.keyboards import get_inline_keyboard
from services.roadmaps.models import Roadmap
from services.users.models import User

#HERE #('', ''),

BACK_AND_DOWN = get_inline_keyboard(
            ('Назад ⬅️', 'on_previosl_menu'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
            sizes=(2,),
        )

# Главное меню менеджера
MANAGER_MAIN_MENU_KB = get_inline_keyboard(
    ('Перейдите в меню менеджера:',
     'manager_menu'),
    placeholder='Вы находитесь в главном меню менеджера',
    sizes=(1,),
)

MENU_MANAGER_KB = get_inline_keyboard(
    ('Мои стажеры 👥', 'my_interns_menu'),
    ('Управление дорожными картами 📖', 'manage_roadmaps'),
    ('Управление тестами 🙋‍♂️', 'manage_tests'),
    ('На главное меню', 'manager_back_main_menu'),
    placeholder='Вы находитесь в меню менеджера',
    sizes=(1, 1, 1, 1),
)


#Roadmaps
MENU_ROADMAPS_KB = get_inline_keyboard(
    ('Список дорожных карт', 'roadmaps_list'),
    ('Назад ⬅️', 'on_previosl_menu'),
    ('Отмена 🛑', 'cancel_to_menu_manager'),
    placeholder='Вы находитесь в меню управления дорожными картами',
    sizes=(1, 2),
)


def get_roadmaps_list_keyboard(
    roadmaps: list,
    page: int = 0,
    per_page: int = 5,
) -> InlineKeyboardMarkup:
    len_roadmaps = len(roadmaps)
    buttons = [
        (f'{roadmap.name}',
         f'current_roadmaps_{roadmap.id}') for roadmap in roadmaps
    ]
    navigation_buttons = []
    if page > 0:
        navigation_buttons.append(('Предыдущее ◀️', f'prev_page_{page-1}'))
    if (page + 1) * per_page < len_roadmaps:
        navigation_buttons.append(('Дальше ▶️', f'next_page_{page+1}'))
    buttons.extend(navigation_buttons)
    buttons.extend(
        [
            ('Назад ⬅️', 'back_manage_roadmaps'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )

    return get_inline_keyboard(
        *buttons,
        sizes=(1,) * len_roadmaps + (2, 2),
        placeholder='Выберите дорожную карту',
    )


def get_roadmap_info_keyboard_edit_abort(
    roadmap: Roadmap,
) -> InlineKeyboardMarkup:
    buttons =[
        ('Назначить стажеру',
         'menu_manager_for_interns_add_roadmap'),
        ('Редактировать дорожную карту 🖊️ ',
         f'roadmap_edit_{roadmap.id}'),
        ('Заблокировать дорожную карту 🔒 ',
         'roadmap_abort'),
    ]

    buttons.extend(
        [
            ('Назад ⬅️', 'back_roadmaps_list'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1, 1, 1, 2),
    )


GET_ROADMAP_FOR_INTERN_CONFIRM_KB = get_inline_keyboard(
    ('Назначить', 'assign_roadmap'),
    ('Назад ⬅️', 'back_menu_manager_for_interns_add_roadmap'),
    ('Отмена 🛑', 'cancel_to_menu_manager'),
    sizes=(1, 2),
)


def get_users_list_roadmap_keyboard(
    users: list,
    page: int = 0,
    per_page: int = 5,
) -> InlineKeyboardMarkup:
    len_users = len(users)
    buttons = [
        (f'{user.first_name}'
         f'{user.last_name}',
         f'add_rdmap_intern_{user.id}') for user in users
    ]
    navigation_buttons = []
    if page > 0:
        navigation_buttons.append(('⬅️ Предыдущая', f'prev_page_{page-1}'))
    if (page + 1) * per_page < len_users:
        navigation_buttons.append(('Следующая ➡️', f'next_page_{page+1}'))
    buttons.extend(navigation_buttons)
    buttons.extend(
        [
            ('Назад ⬅️', 'back_current_roadmaps'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1,) * len_users + (2,),
        placeholder='Выберите пользователя',
    )


def get_roadmap_current_edit(
    roadmap: Roadmap,
) -> InlineKeyboardMarkup:
    buttons = [
        ('Редактировать текущую дорожную карту 🖊️',
         f'edit_current_roadmap_{roadmap.id}'),
         #TODO убрать id, новая фукнция для тойже карты под новым именем
        ('Редактировать дорожную \n\n'
         'карту под новым именем 🖊️',
         f'roadmap_create_new_name_{roadmap.id}'),
    ]

    buttons.extend(
        [
            ('Назад ⬅️', 'manager_back_interns_menu'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1, 1, 2),
    )


EDIT_CURRENT_ROADMAP_KB = get_inline_keyboard(
    ('Назад ⬅️', 'back'),
    ('Отмена 🛑', 'cancel_to_menu_manager'),
    placeholder='Вы находитесь в меню редактирования текущей дорожной карты',
    sizes=(2,),
)

MENU_MANAGER_ROADMAP_EDIT_KB = get_inline_keyboard(
    ('Изменить наименование 🖊️', 'edit_roadmap_name'),
    ('Изменить статус активности 🖊️', 'edit_roadmap_status'),
    ('Назад ⬅️', 'back'),
    ('Отмена 🛑', 'cancel_to_menu_manager'),
    placeholder='Вы находитесь в меню редактирования текущей дорожной карты',
    sizes=(1, 1, 2),
)


def manager_roadmap_status_selection_keyboard(
        list_status: list,
) -> InlineKeyboardMarkup:
    len_status = len(list_status)
    buttons = [
        (f'{status}',
         f'current_change_roadmap_{status}') for status in list_status
    ]

    buttons.extend(
        [
            ('Назад ⬅️', 'on_previosl_menu'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )

    return get_inline_keyboard(
        *buttons,
        sizes=(1,) * len_status + (2,),
        placeholder='Выберите существующий статус',
    )


MANAGER_ROADMAP_EDIT_SELECTION_KB = get_inline_keyboard(
    ('Введите новое имя: 🖊️', 'edit_roadmap_name'),
    ('Выберите нужный статус: 🖊️', 'edit_roadmap_status'),
    ('Назад ⬅️', 'on_previosl_menu'),
    ('Отмена 🛑', 'cancel_to_menu_manager'),
    placeholder='Выберите нужный параметр',
    sizes=(1, 1, 2),
)


# Клавиатуры для для меню по стажёрам

def get_users_list_keyboard(
    users: list,
    page: int = 0,
    #total_users: int = 0,
    per_page: int = 5,
) -> InlineKeyboardMarkup:
    len_users = len(users)
    buttons = [
        (f'{user.first_name}'
         f'{user.last_name or ""}',
         f'list_intern_{user.id}') for user in users
    ]
    navigation_buttons = []
    if page > 0:
        navigation_buttons.append(('⬅️ Предыдущая', f'prev_page_{page-1}'))
    if (page + 1) * per_page < len_users:
        navigation_buttons.append(('Следующая ➡️', f'next_page_{page+1}'))
    buttons.extend(navigation_buttons)
    buttons.extend(
        [
            ('Назад ⬅️', 'on_previosl_menu'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1,) * len_users + (2,),
        placeholder='Выберите пользователя',
    )


def get_abort_intern_keyboard(
    intern: User,
) -> InlineKeyboardMarkup:

    buttons =[
        ('Прекратить стажировку 🚫',
         f'confirm_abort_internship_{intern.id}') ]

    buttons.extend(
        [
            ('Назад ⬅️', 'manager_back_interns_menu'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1, 2),
    )


def get_invite_intern_keyboard(
    intern: User,
) -> InlineKeyboardMarkup:

    buttons =[
        ('Выслать приглашение?',
         f'confirm_invite_internship_{intern.id}') ]

    buttons.extend(
        [
            ('Назад ⬅️', 'on_previosl_menu'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1, 2),
    )


def get_invite_intern_confirm_keyboard(
    intern: User,
) -> InlineKeyboardMarkup:

    buttons =[
        ('Пригласить на стажировку 📲?',
         f'internship_invite_{intern.id}'),
    ]

    buttons.extend(
        [
            ('Назад ⬅️', 'on_previosl_menu'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1, 2),
    )


def get_abort_intern_confirm_keyboard(
    intern: User,
) -> InlineKeyboardMarkup:

    buttons =[
        (f'Прекратить стажировку 🚫?_{intern.id}', #TODO убрать id
         f'internship_abort_{intern.id}') ]

    buttons.extend(
        [
            ('Назад ⬅️', 'manager_back_menu_info_untern'),
            ('Отмена 🛑', 'cancel_to_menu_manager'),
        ],
    )
    return get_inline_keyboard(
        *buttons,
        sizes=(1, 2),
    )


# Клавиатуры для тестов
MENU_MANAGER_HANDLING_TEST_KB = get_inline_keyboard(
    ('Список тестов 📚', 'button_tests_list'),
    ('Создать тест ✅', 'create_test'),
    ('Назад ⬅️', 'on_previosl_menu'),
    ('Отмена 🛑', 'cancel_to_menu_manager'),
    placeholder='Вы находитесь в меню управления тестами',
    sizes=(1, 1, 2),
)


MENU_MANAGER_CASE_TEST_KB = get_inline_keyboard(
    # *tests_tuple,
    ('Предыдущее ◀️', 'previous'),
    ('Дальше ▶️', 'next'),
    ('Назад ⬅️', 'on_previosl_menu'),
    ('Отмена 🛑', 'cancel_to_menu_manager'),
    placeholder='Список Ваших тестов',
    sizes=(1, 1, 2, 2),
)


MENU_MANAGER_FOR_INFO_TEST_BLOCK = get_inline_keyboard(
    ('Редактировать 🖊️', 'update_test'),
    ('Заблокировать 🔒', 'block_test'),
    ('Назад ⬅️', 'on_previosl_menu'),
    ('Отмена 🛑', 'cancel_in_menu_manager'),
    sizes=(1, 2),
    placeholder='Выберите действие',
)


MENU_MANAGER_FOR_INFO_TEST_UNBLOCK = get_inline_keyboard(
    ('Редактировать 🖊️', 'update_test'),
    ('Разблокировать 🔓', 'unblock_test'),
    ('Назад ⬅️', 'my_interns_menu'),
    ('Отмена 🛑', 'cancel_in_menu_manager'),
    sizes=(1, 2),
    placeholder='Выберите действие',
)
