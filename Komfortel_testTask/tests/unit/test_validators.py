import pytest
from datetime import date, datetime
from unittest.mock import patch # Для подмены date.today()

# Импортируем сам валидатор и его кастомные исключения
from src.app.validators import ( # Предполагаемый путь
    RegistrationValidator,
    InvalidPhoneFormatError,
    UnsupportedCountryCodeError,
    InvalidDateFormatError,
    AgeValidationError,
    RegistrationError # Если базовое исключение где-то используется напрямую
)

# --- Фикстура Pytest ---
@pytest.fixture
def validator():
    """Возвращает новый экземпляр RegistrationValidator для каждого теста."""
    return RegistrationValidator()

# --- Тесты для метода clean_phone ---

def test_clean_phone_success_simple(validator):
    """Проверяет очистку и валидацию корректного номера."""
    phone = "+15551234567"
    assert validator.clean_phone(phone) == phone

def test_clean_phone_success_with_formatting(validator):
    """Проверяет очистку номера с пробелами, скобками и дефисами."""
    phone_with_format = "+1 (555) 123-4567"
    expected_phone = "+15551234567"
    assert validator.clean_phone(phone_with_format) == expected_phone

def test_clean_phone_empty(validator):
    """Проверяет пустую строку номера телефона."""
    with pytest.raises(InvalidPhoneFormatError, match="Номер телефона не может быть пустым."):
        validator.clean_phone("")

def test_clean_phone_none(validator):
    """Проверяет None в качестве номера телефона."""
    with pytest.raises(InvalidPhoneFormatError, match="Номер телефона не может быть пустым."):
        validator.clean_phone(None)

def test_clean_phone_missing_plus(validator):
    """Проверяет номер без начального плюса."""
    with pytest.raises(InvalidPhoneFormatError, match="Номер телефона должен начинаться с '+'."):
        validator.clean_phone("15551234567")

def test_clean_phone_wrong_length(validator):
    """Проверяет номер с некорректной длиной после кода страны."""
    with pytest.raises(InvalidPhoneFormatError, match="Некорректный формат номера телефона. Ожидается: \\+1XXXXXXXXXX"):
        validator.clean_phone("+1555123456") # 9 цифр вместо 10

    with pytest.raises(InvalidPhoneFormatError, match="Некорректный формат номера телефона. Ожидается: \\+1XXXXXXXXXX"):
        validator.clean_phone("+155512345678") # 11 цифр вместо 10

def test_clean_phone_invalid_characters_after_cleaning(validator):
    """Проверяет номер с недопустимыми символами, которые не должны быть удалены."""
    with pytest.raises(InvalidPhoneFormatError, match="Некорректный формат номера телефона. Ожидается: \\+1XXXXXXXXXX"):
        validator.clean_phone("+1555123456A") # Буква A не должна быть в результате

def test_clean_phone_unsupported_country_code(validator):
    """Проверяет номер с неподдерживаемым кодом страны."""
    with pytest.raises(UnsupportedCountryCodeError, match="Неподдерживаемый код страны. Поддерживаются только: \\+1"):
        validator.clean_phone("+447911123456") # +44 не поддерживается

def test_clean_phone_unsupported_country_code_short(validator):
    """Проверяет короткий код страны, не соответствующий паттерну."""
    with pytest.raises(UnsupportedCountryCodeError, match="Неподдерживаемый код страны. Поддерживаются только: \\+1"):
        validator.clean_phone("+25551234567") # +2 не поддерживается

# --- Тесты для метода check_age ---

# Используем unittest.mock.patch для подмены date.today()
# Это позволяет нам контролировать "текущую" дату в тестах.

@patch('src.my_app.validators.date') # Патчим объект date из модуля validators
def test_check_age_success_18_years_old_today(mock_date, validator):
    """Проверяет, что ровно 18 лет считается валидным."""
    # Устанавливаем "сегодняшнюю" дату для теста
    mock_date.today.return_value = date(2023, 1, 15)
    birth_date_str = "15.01.2005" # Ровно 18 лет назад

    assert validator.check_age(birth_date_str) is True

@patch('src.my_app.validators.date')
def test_check_age_success_over_18_years_old(mock_date, validator):
    """Проверяет, что старше 18 лет считается валидным."""
    mock_date.today.return_value = date(2023, 1, 15)
    birth_date_str = "14.01.2005" # Один день после 18-летия
    assert validator.check_age(birth_date_str) is True

@patch('src.my_app.validators.date')
def test_check_age_under_18_years_old(mock_date, validator):
    """Проверяет, что возраст меньше 18 лет вызывает ошибку."""
    mock_date.today.return_value = date(2023, 1, 15)
    birth_date_str = "16.01.2005" # Один день до 18-летия
    with pytest.raises(AgeValidationError, match="Пользователь должен быть старше 18 лет."):
        validator.check_age(birth_date_str)

@patch('src.my_app.validators.date')
def test_check_age_born_today_underage(mock_date, validator):
    """Проверяет, что родившийся сегодня не проходит по возрасту (если не 0 лет минимум)."""
    mock_date.today.return_value = date(2023, 1, 15)
    birth_date_str = "15.01.2023" # Родился сегодня
    with pytest.raises(AgeValidationError, match="Пользователь должен быть старше 18 лет."):
        validator.check_age(birth_date_str)


def test_check_age_empty_date(validator):
    """Проверяет пустую строку даты рождения."""
    with pytest.raises(InvalidDateFormatError, match="Дата рождения не может быть пустой."):
        validator.check_age("")

def test_check_age_none_date(validator):
    """Проверяет None в качестве даты рождения."""
    with pytest.raises(InvalidDateFormatError, match="Дата рождения не может быть пустой."):
        validator.check_age(None)

def test_check_age_invalid_format(validator):
    """Проверяет дату с некорректным форматом (например, ГГГГ-ММ-ДД)."""
    with pytest.raises(InvalidDateFormatError, match="Некорректный формат даты рождения. Ожидаемый формат: %d\\.%m\\.%Y"):
        validator.check_age("2000-01-01")

def test_check_age_malformed_date_values(validator):
    """Проверяет дату с невозможными значениями (например, 32 день)."""
    with pytest.raises(InvalidDateFormatError, match="Некорректный формат даты рождения. Ожидаемый формат: %d\\.%m\\.%Y"):
        validator.check_age("32.01.2000") # Несуществующий день

    with pytest.raises(InvalidDateFormatError, match="Некорректный формат даты рождения. Ожидаемый формат: %d\\.%m\\.%Y"):
        validator.check_age("01.13.2000") # Несуществующий месяц

    with pytest.raises(InvalidDateFormatError, match="Некорректный формат даты рождения. Ожидаемый формат: %d\\.%m\\.%Y"):
        validator.check_age("29.02.2001") # Невисокосный год