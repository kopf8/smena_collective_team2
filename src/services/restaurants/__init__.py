# Импорт с псевдонимами при необходимости
from .admin import RestaurantModelAdmin as RestaurantModelAdmin

# Экспорт только нужных классов
__all__ = ['RestaurantModelAdmin']
