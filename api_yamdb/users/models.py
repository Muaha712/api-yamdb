from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Расширение для модели пользователя."""

    class UserRole(models.TextChoices):
        """Пользовательские роли."""

        ADMIN = 'admin', 'Администратор'
        MODERATOR = 'moderator', 'Модератор'
        USER = 'user', 'Пользователь'

    role = models.CharField(
        'Роль',
        max_length=100,
        choices=UserRole.choices,
        default=UserRole.USER,
        blank=False, null=False,
    )
    bio = models.TextField(
        'Биография', max_length=500, blank=True,
        help_text='Биография пользователя. Максимум 500 символов.',
    )
    confirmation_code = models.UUIDField(
        'Код подтверждения', editable=False, blank=True, null=True,
    )
