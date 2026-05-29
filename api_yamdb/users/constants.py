from django.db import models


class UserRoles(models.TextChoices):
    """Пользовательские роли."""

    ADMIN = 'admin', 'Администратор'
    MODERATOR = 'moderator', 'Модератор'
    USER = 'user', 'Пользователь'


ROLE_MAX_LENGTH = 96
USERNAME_MAX_LENGTH = 150
EMAIL_MAX_LENGTH = 254
