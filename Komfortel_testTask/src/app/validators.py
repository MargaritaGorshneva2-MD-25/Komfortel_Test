import re
from datetime import datetime, date
from typing import Pattern

# Пользовательское исключение для более понятных ошибок валидации
class ValidationError(Exception):
    """
    Пользовательское исключение для ошибок валидации.
    """
    def __init__(self, message: str):
        super().__init__(message)

class RegistrationValidator:
    """
    Класс-валидатор для данных регистрации пользователя,
    сфокусированный на валидации возраста и номера телефона.
    """
    MIN_AGE: int = 18
    # Регулярное выражение для номеров телефонов в формате E.164 (упрощенное для общих случаев)
    # Позволяет начинаться с '+' с последующими 7-15 цифрами. Можно использовать более сложные шаблоны.
    PHONE_PATTERN: Pattern[str] = re.compile(r"^\+\d{7,15}$")

    @staticmethod
    def check_age(birth_date_str: str) -> bool:
        """
        Определяет, достиг ли пользователь 18 лет или старше на основе строки даты рождения.
        Вызывает ValidationError для неверных форматов даты.
        Возвращает False, если пользователь еще не достиг 18 лет или дата рождения в будущем.

        Аргументы:
            birth_date_str: Дата рождения пользователя в формате 'YYYY-MM-DD'.

        Возвращает:
            True, если пользователю 18 лет или больше, False в противном случае.

        Вызывает:
            ValidationError: Если birth_date_str не в формате 'YYYY-MM-DD'.
        """
        try:
            birth_date: date = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValidationError(
                f"Неверный формат даты рождения. Ожидается 'YYYY-MM-DD', получено '{birth_date_str}'."
            )

        today: date = date.today()

        # Проверяем, не является ли дата рождения в будущем
        if birth_date > today:
            return False

        # Вычисляем возраст
        age: int = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

        return age >= RegistrationValidator.MIN_AGE

    @staticmethod
    def clean_phone(phone_str: str) -> str:
        """
        Очищает "грязную" строку номера телефона и форматирует ее в E.164.
        Вызывает ValidationError, если очищенный номер недействителен.

        Аргументы:
            phone_str: Необработанная строка номера телефона (например, "8 (999) 123-44-55").

        Возвращает:
            Номер телефона в формате E.164 (например, "+79991234455").

        Вызывает:
            ValidationError: Если номер телефона недействителен (например, недостаточно цифр,
                             неверный формат после очистки).
        """
        if not isinstance(phone_str, str):
            raise ValidationError("Номер телефона должен быть строкой.")

        # Удаляем все нецифровые символы
        digits_only: str = re.sub(r'\D', '', phone_str)

        # Обрабатываем российские номера, начинающиеся с '8' или '7'
        if digits_only.startswith('8'):
            # Заменяем ведущую '8' на '+7'
            cleaned_phone = '+7' + digits_only[1:]
        elif digits_only.startswith('7'):
            # Предполагаем, что это уже +7 без плюса, добавляем его
            cleaned_phone = '+' + digits_only
        elif digits_only.startswith('9') and len(digits_only) == 10:
            # Распространенный случай для российских номеров без префикса 7/8, предполагаем +7
            cleaned_phone = '+7' + digits_only
        elif digits_only.startswith('0') and len(digits_only) == 10: # для некоторых стран начинается с 0
            # Распространенный случай для некоторых стран без известного кода страны, обрабатываем на основе контекста
            raise ValidationError(f"Неизвестный формат номера телефона. Номер '{phone_str}' не может быть очищен до E.164.")
        elif digits_only.startswith('+'): # Уже содержит знак плюса
            cleaned_phone = digits_only # Оставляем как есть, будет проверено regex
        else:
            # Если начинается с чего-то еще, или слишком короткий для действительного международного номера,
            # или просто не соответствует общим шаблонам, пытаемся добавить '+' если его нет.
            if digits_only: # Если есть хоть какие-то цифры, предполагаем, что может отсутствовать '+'
                 cleaned_phone = '+' + digits_only
            else:
                raise ValidationError("Номер телефона не содержит цифр.")


        # Проверяем на соответствие шаблону E.164
        if not RegistrationValidator.PHONE_PATTERN.fullmatch(cleaned_phone):
            raise ValidationError(
                f"Некорректный номер телефона '{phone_str}'. "
                f"Ожидаемый формат E.164 (например, +79991234455). "
                f"Получено после очистки: '{cleaned_phone}'"
            )

        return cleaned_phone