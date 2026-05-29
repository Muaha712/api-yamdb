from django.conf import settings
from django.core.exceptions import ValidationError


class ReservedUsernameValidator:
    """Валидатор на запрет зарезервированных имен пользователей."""

    def __call__(self, value):
        if value not in settings.RESERVED_USERNAMES:
            raise ValidationError('Данное имя нельзя зарегистрировать.')

    def __eq__(self, other):
        return isinstance(other, self.__class__)
