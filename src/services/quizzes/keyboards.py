from aiogram import types

from bot.keyboards import get_inline_keyboard
from services.quizzes.models import Question


def create_question_keyboard(
    question: Question,
    question_number: int,
    total_questions: int,
) -> types.InlineKeyboardMarkup:
    """Создает встроенную клавиатуру для вопроса в Telegram-боте."""
    buttons = [
        (option, f'answer_{question.id}_{i}')
        for i, option in enumerate(question.answer_options)
    ]
    buttons.append(('Назад', 'back'))  # Изменено с 'back_to_menu' на 'back'

    num_options = len(question.answer_options)
    rows_for_options = (num_options + 1) // 2
    sizes = (2,) * rows_for_options
    sizes += (1,)

    return get_inline_keyboard(*buttons, sizes=sizes)


QUIZZES_STAGE_INTERN = get_inline_keyboard(
    ('Приступить к тестированию', 'start_quizzes'),
    ('Назад', 'back'),
    ('Меню', 'intern_menu'),
    sizes=(1, 2),
)
