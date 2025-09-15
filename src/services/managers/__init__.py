# Импорт с псевдонимами при необходимости
from .admin import ManagerModelAdmin as ManagerModelAdmin

# Экспорт только нужных классов
__all__ = ['ManagerModelAdmin']
