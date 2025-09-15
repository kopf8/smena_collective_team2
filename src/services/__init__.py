from core.db import Base  # noqa
from services.managers.models import Manager  # noqa
from services.quizzes.models import Question, Test, TestResult  # noqa
# Импортируем все модели в правильном порядке
from services.restaurants.models import Restaurant  # noqa
from services.roadmaps.models import (Checkpoint, Feedback,  # noqa
                                      FeedbackResult, Notice, NoticeResult,
                                      Roadmap)
from services.users.models import (Admin, Intern, Invitation,  # noqa
                                   RoadmapIntern, User)
