from bot.keyboards import get_inline_keyboard
from constants_kb.intern import (
                                 ABORT_INTERNSHIP_BUTTON,
                                 BACK_BUTTON,
                                 BACK_TO_MAIN_BUTTON,
                                 CONFIRM_BUTTON,
                                 CONTACT_MANAGER_BUTTON,
                                 FEEDBACK_BUTTON,
                                 NOTICE_BUTTON,
                                 REACTION_BUTTON_1,
                                 REACTION_BUTTON_2,
                                 REACTION_BUTTON_3,
                                 ROADMAP_STAGE_BUTTON,
                                 START_QUIZ_BUTTON,
                                 TEST_BUTTON,
                                 WRITE_MESSAGE_BUTTON,
)

BACK = (BACK_BUTTON, 'back')
MENU = (BACK_TO_MAIN_BUTTON, 'intern_menu')

# Главное меню
INTERN_MAIN_MENU_KB = get_inline_keyboard(
    (ROADMAP_STAGE_BUTTON, 'intern_roadmaps_stage'),
    (ABORT_INTERNSHIP_BUTTON, 'stop_internship'),
    (CONTACT_MANAGER_BUTTON, 'contact_manager'),
    placeholder='Вы находитесь на экране главного меню',
    sizes=(1, 1, 1),
)

# 1. Ветка - этап роудмапа
INTERN_ROADMAPS_NOTICE_STAGE_KB = get_inline_keyboard(
    (NOTICE_BUTTON, 'intern_notice'),
    (BACK_TO_MAIN_BUTTON, 'intern_menu'),
    placeholder='Вы находитесь на экране этапов дорожных карт',
    sizes=(1,),
)
INTERN_ROADMAPS_QUIZZES_STAGE_KB = get_inline_keyboard(
    (TEST_BUTTON, 'intern_quizzes'),
    (BACK_TO_MAIN_BUTTON, 'intern_menu'),
    placeholder='Вы находитесь на экране этапов дорожных карт',
    sizes=(1,),
)
INTERN_ROADMAPS_FEEDBACK_STAGE_KB = get_inline_keyboard(
    (FEEDBACK_BUTTON, 'intern_feedback'),
    (BACK_TO_MAIN_BUTTON, 'intern_menu'),
    placeholder='Вы находитесь на экране этапов дорожных карт',
    sizes=(1,),
)
# 1.1 Уведомление
NOTICE_KB = get_inline_keyboard(
    (REACTION_BUTTON_1, 'reaction1'),
    (REACTION_BUTTON_2, 'reaction2'),
    (REACTION_BUTTON_3, 'reaction3'),
    sizes=(1, 1, 1),
)
# 1.2 Тест
INTERN_QUIZZES_KB = get_inline_keyboard(
    (START_QUIZ_BUTTON, 'start_quizzes'),
    BACK,
    MENU,
    placeholder='Тест.',
    sizes=(1, 2),
)
# 1.3 Обратная связь
INTERN_FEEDBACK_KB = get_inline_keyboard(
    (CONFIRM_BUTTON, 'confirm'),
    BACK,
    MENU,
    placeholder='Обратная связь',
    sizes=(1, 2),
)
# 2. Ветка - прекратит стажировку
# 2.1 Прекратить стажировку
STOP_INTERNSHIOP_KB = get_inline_keyboard(
    ('Да', 'yes'),
    ('Нет', 'intern_menu'),
    placeholder='Вы хотите прекратить стажировку?',
    sizes=(1, 1),
)

# 2.2 Да
CAUSE_STOP_INTERNSHIOP_KB = get_inline_keyboard(
    (WRITE_MESSAGE_BUTTON, 'send'),
    placeholder='Напишите причину прекращения стажировки.',
    sizes=(1,),
)

# 3. Ветка - Связь с менеджером
# 3.1 Связь с менеджером
INTERN_CONNECTION_MANAGER_KB = get_inline_keyboard(
    (CONTACT_MANAGER_BUTTON, 'contact_manager'),
    (BACK_TO_MAIN_BUTTON, 'intern_menu'),
    placeholder='Связь с менеджером',
    sizes=(1, 1),
)

# 3.2 Диалог с менеджером
INTERN_DIALOG_MANAGER_KB = get_inline_keyboard(
    (WRITE_MESSAGE_BUTTON, 'write_message'),
    (BACK_TO_MAIN_BUTTON, 'intern_menu'),
    placeholder='Связь с менеджером',
    sizes=(1, 1),
)
