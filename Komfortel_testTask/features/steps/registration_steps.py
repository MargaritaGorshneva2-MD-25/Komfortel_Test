from behave import *
from datetime import date # date используется для fromisoformat
import unittest.mock as mock # Этот импорт необходим, так как context.mock_date_class
                            # создается с помощью unittest.mock в environment.py
                            # и мы взаимодействуем с ним здесь.
import re # Если используется для валидации в validator

# Шаги инициализации и перехода
@given('я нахожусь на странице регистрации')
def step_on_registration_page(context):
    context.page = {}  # Имитация полей страницы регистрации
    context.result_message = ""

@when('я ввожу имя "{name}"')
def step_enter_name(context, name):
    context.page['name'] = name

@when('я ввожу почту "{email}"')
def step_enter_email(context, email):
    context.page['email'] = email

@when('я ввожу пароль "{password}"')
def step_enter_password(context, password):
    context.page['password'] = password

@when('я повторяю пароль "{confirm_password}"')
def step_confirm_password(context, confirm_password):
    context.page['confirm_password'] = confirm_password

@when('я ввожу дату рождения "{birth_date_str}"')
def step_enter_birth_date(context, birth_date_str):
    try:
        context.page['birth_date'] = date.fromisoformat(birth_date_str)
    except ValueError:
        context.page['birth_date'] = None # Неверный формат даты

# Шаг для мокирования даты (ТЕПЕРЬ БУДЕТ РАБОТАТЬ КОРРЕКТНО!)
@when('сегодня "{current_date_str}"')
def step_today_is(context, current_date_str):
    """
    Мокирует текущую дату для проверки граничных случаев с датой рождения.
    context.mock_date_class будет установлен из environment.py.
    """
    # Убедимся, что mock_date_class доступен (его инициализирует before_all)
    # и сбрасываем его return_value, чтобы установить конкретную дату для сценария.
    if hasattr(context, 'mock_date_class'):
        context.mock_date_class.today.return_value = date.fromisoformat(current_date_str)
    else:
        # Этого не должно произойти, если environment.py корректно настроен,
        # но на всякий случай можно добавить предупреждение.
        print("ПРЕДУПРЕЖДЕНИЕ: mock_date_class не найден в контексте. Мокирование даты не работает.")


@when('я нажимаю кнопку "Зарегистрироваться"')
def step_click_register_button(context):
    context.result_message = context.validator.validate(
        name=context.page.get('name'),
        email=context.page.get('email'),
        password=context.page.get('password'),
        confirm_password=context.page.get('confirm_password'),
        birth_date=context.page.get('birth_date')
    )

# Шаги проверки
@then('я вижу сообщение "{expected_message}"')
def step_see_message(context, expected_message):
    assert context.result_message == expected_message, \
        f"Ожидалось: '{expected_message}', Получено: '{context.result_message}'"