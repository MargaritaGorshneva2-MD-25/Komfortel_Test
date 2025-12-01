from src.app.validators import RegistrationValidator
from datetime import date
import unittest.mock as mock


def before_all(context):
    """
    Выполняется один раз перед всеми сценариями.
    Здесь можно инициализировать глобальные ресурсы.
    """
    context.validator = RegistrationValidator()

    # Запускаем глобальный патч для datetime.date.today
    # Это позволит мокировать сегодняшнюю дату для всех сценариев,
    # где это необходимо (например, в check_age).
    # Мы его запускаем здесь, а останавливаем в after_all.
    global_patcher = mock.patch('datetime.date', mock.Mock(wraps=date))
    context.mock_date_class = global_patcher.start()
    # Сохраняем патчер, чтобы можно было его остановить в after_all
    context.global_date_patcher = global_patcher


def before_scenario(context, scenario):
    """
    Выполняется перед каждым сценарием.
    Здесь можно сбросить состояние моков или контекста.
    """
    # Сбрасываем дату на фактическую, если она не была установлена в сценарии,
    # или на конкретное значение, если сценарий его задает.
    # По умолчанию mock_date_class.today() будет возвращать реальную дату,
    # пока мы ее не переопределим в шаге 'сегодня "{current_date_str}"'.
    if hasattr(context, 'mock_date_class'):
        context.mock_date_class.today.return_value = date.today() # Сбрасываем мок на текущую дату


def after_scenario(context, scenario):
    """
    Выполняется после каждого сценария.
    Здесь можно очистить ресурсы или проверить состояние.
    """
    # В данном случае, с глобальным патчем, здесь ничего специфичного для очистки не требуется,
    # так как мок управляется before_scenario и after_all.
    pass

def after_all(context):
    """
    Выполняется один раз после всех сценариев.
    Здесь можно очистить глобальные ресурсы.
    """
    if hasattr(context, 'global_date_patcher'):
        context.global_date_patcher.stop() # Останавливаем глобальный патч