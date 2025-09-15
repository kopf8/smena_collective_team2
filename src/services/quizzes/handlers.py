from datetime import datetime

from aiogram import F, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards import get_inline_keyboard
from crud.quizzes import get_active_tests, get_test_by_id
from services.users.models import Intern, User

from .keyboards import (
    QUIZZES_STAGE_INTERN,
    create_question_keyboard,
    )
from .models import TestResult

router_quizzes = Router()


class QuizState(StatesGroup):
    """Класс состояний FSM для управления процессом прохождения тестов."""

    QUIZZES_MENU = State()
    QUIZZES_IN_PROGRESS = State()
    QUIZZES_PREVIOUS_STEP = State()


def center_text(text: str, width: int = 30) -> str:
    """Центрирует текст, добавляя пробелы слева."""
    text_length = len(text)
    if text_length >= width:
        return text
    spaces = (width - text_length) // 2
    return ' ' * spaces + text


@router_quizzes.message(Command('quizzes'))
async def intern_stage_quizzes_test_command(
    message: types.Message,
    state: FSMContext,
) -> None:
    """Обработчик команды /quizzes для начала тестирования."""
    await state.set_state(QuizState.QUIZZES_MENU)
    await message.answer(
        'Поздравляю, вы прошли еще один день стажировки.\n'
        'Для продолжения вам необходимо пройти тест.',
        reply_markup=QUIZZES_STAGE_INTERN,
    )
    await message.delete()


@router_quizzes.callback_query(F.data == 'intern_quizzes')
async def intern_stage_quizzes(
    callback: types.CallbackQuery,
    state: FSMContext,
) -> None:
    """Обработчик callback-запроса для перехода в меню тестов стажера."""
    await state.set_state(QuizState.QUIZZES_MENU)
    await callback.message.answer(
        'Поздравляю, вы прошли еще один день стажировки.\n'
        'Для продолжения вам необходимо пройти тест.',
        reply_markup=QUIZZES_STAGE_INTERN,
    )
    await callback.message.delete()


@router_quizzes.callback_query(F.data == 'start_quizzes')
async def show_quizzes_menu(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    """Обрабатывает callback для отображения меню с доступными тестами."""
    await state.set_state(QuizState.QUIZZES_MENU)
    tests = await get_active_tests(async_session)

    if not tests:
        await callback.message.answer('Нет доступных тестов.')
        await callback.message.delete()
        return

    buttons = [(test.name, f'quiz_{test.id}') for test in tests]
    buttons.append(('Назад', 'back'))
    keyboard = get_inline_keyboard(*buttons, sizes=(1,) * len(tests) + (1,))

    await callback.message.answer(
        'Выберите тест для прохождения:',
        reply_markup=keyboard,
    )
    await callback.message.delete()


@router_quizzes.callback_query(
    QuizState.QUIZZES_MENU,
    F.data.startswith('quiz_'),
)
async def start_quiz(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    """Запускает тест на основе выбранного пользов. идентификатора теста."""
    test_id = int(callback.data.split('_')[1])
    test = await get_test_by_id(async_session, test_id)
    if not test:
        await callback.message.answer('Тест не найден!')
        await callback.message.delete()
        return

    questions = [tq.question for tq in test.question_links]
    if not questions:
        await callback.message.answer('У теста нет вопросов!')
        await callback.message.delete()
        return

    await state.update_data(
        test_id=test_id,
        questions=questions,
        current_question_index=0,
        score=0,
        total_questions=len(questions),
        started_at=datetime.now(),
    )

    await state.set_state(QuizState.QUIZZES_IN_PROGRESS)
    question = questions[0]
    await callback.message.answer(
        f'Вопрос № {question.id}\n{center_text(question.question)}',
        reply_markup=create_question_keyboard(question, 1, len(questions)),
    )
    await callback.message.delete()


@router_quizzes.callback_query(
    QuizState.QUIZZES_IN_PROGRESS,
    F.data.startswith('answer_'),
)
async def process_answer(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    """Обрабатывает ответ пользователя на вопрос теста."""
    _, question_id, answer_index = callback.data.split('_')
    state_data = await state.get_data()
    questions = state_data['questions']
    current_index = state_data['current_question_index']
    score = state_data['score']
    test_id = state_data['test_id']
    total_questions = state_data['total_questions']

    current_question = questions[current_index]
    selected_answer = current_question.answer_options[int(answer_index)]
    if (
        current_question.id == int(question_id)
        and selected_answer == current_question.correct_option
    ):
        score += 1
        await state.update_data(score=score)

    stmt = (
        select(Intern)
        .join(User)
        .where(
            User.telegram_id == callback.from_user.id,
        )
    )
    result = await async_session.execute(stmt)
    intern = result.scalars().first()

    if not intern:
        await callback.message.answer(
            '❌ Ошибка: ваш аккаунт не найден в системе',
        )
        await callback.message.delete()
        return

    next_index = current_index + 1
    if next_index < total_questions:
        next_question = questions[next_index]
        await state.update_data(current_question_index=next_index)
        question_text = (
            f'Вопрос №{next_index + 1}\n'
            f'{next_question.question}\n'
        )
        await callback.message.answer(
            question_text,
            reply_markup=create_question_keyboard(
                next_question,
                next_index + 1,
                total_questions,
            ),
        )
    else:
        test_result = await async_session.execute(
            insert(TestResult)
            .values(
                test_id=test_id,
                intern_id=intern.id,
                score=score,
                total_question=total_questions,
                started_at=state_data['started_at'],
                finished_at=datetime.now(),
            )
            .returning(TestResult),
        )
        test_result = test_result.scalar_one()
        await async_session.commit()

        await callback.message.answer(
            f'"Ожидайте следующую контрольную точку"\n'
            f'Результат: Правельных ответов {score} из {total_questions}',
            )
        await state.clear()

    await callback.message.delete()


@router_quizzes.callback_query(F.data == 'back')
async def back_handler(
    callback: types.CallbackQuery,
    state: FSMContext,
    async_session: AsyncSession,
) -> None:
    """Обработчик кнопки 'Назад' с возвратом на предыдущий шаг."""
    current_state = await state.get_state()
    if current_state == QuizState.QUIZZES_MENU.state:
        # Возвращаемся к начальному сообщению
        await callback.message.answer(
            'Вы вернулись в меню тестов\n'
            'Для продолжения вам необходимо пройти тест.',
            reply_markup=QUIZZES_STAGE_INTERN,
        )
    elif current_state == QuizState.QUIZZES_IN_PROGRESS.state:
        # Возвращаемся к выбору теста
        tests = await get_active_tests(async_session)
        if not tests:
            await callback.message.answer('Нет доступных тестов.')
            await callback.message.delete()
            return

        buttons = [(test.name, f'quiz_{test.id}') for test in tests]
        buttons.append(('Назад', 'back'))
        keyboard = get_inline_keyboard(
            *buttons,
            sizes=(1,) * len(tests) + (1,),
            )
        await callback.message.answer(
            'Выберите тест для прохождения:',
            reply_markup=keyboard,
        )
        await state.set_state(QuizState.QUIZZES_MENU)
    await callback.message.delete()
