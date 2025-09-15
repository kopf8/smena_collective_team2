# Импорт с псевдонимами при необходимости
from .admin import QuestionModelAdmin as QuestionModelAdmin
from .admin import TestModelAdmin as TestModelAdmin
from .admin import TestResultModelAdmin as TestResultModelAdmin
from .models import Question, Test, TestResult  # noqa

# Экспорт только нужных классов
__all__ = ['TestModelAdmin', 'QuestionModelAdmin', 'TestResultModelAdmin']
