from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models

from .constants import MAX_LENGTH_EMAIL, MAX_LENGTH_ROLE, MAX_LENGTH_USERNAME
from .validators import ReservedUsernameValidator


class User(AbstractUser):
    """Расширение для модели пользователя."""

    class UserRoles(models.TextChoices):
        """Пользовательские роли."""

        USER = 'user', 'Пользователь'
        MODERATOR = 'moderator', 'Модератор'
        ADMIN = 'admin', 'Администратор'

    username = models.CharField(
        'Пользователь',
        max_length=MAX_LENGTH_USERNAME,
        unique=True,
        validators=(ReservedUsernameValidator(), UnicodeUsernameValidator()),
    )
    email = models.EmailField(
        'Почта',
        max_length=MAX_LENGTH_EMAIL,
        unique=True,
    )
    role = models.CharField(
        'Роль',
        max_length=MAX_LENGTH_ROLE,
        choices=UserRoles.choices,
        default=UserRoles.USER,
        help_text='Роль пользователя.'
    )
    bio = models.TextField(
        'Биография',
        blank=True,
        help_text='Биография пользователя.',
    )

    @property
    def is_admin(self):
        return (
            self.is_superuser
            or self.role == self.UserRoles.ADMIN
        )

    @property
    def is_moderator(self):
        return self.role == self.UserRoles.MODERATOR

    @property
    def full_name(self):
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        return self.username

    class Meta:
        ordering = ('username',)
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.username
