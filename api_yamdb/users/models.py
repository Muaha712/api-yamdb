from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models

from .constants import (
    UserRoles,
    ROLE_MAX_LENGTH,
    USERNAME_MAX_LENGTH,
    EMAIL_MAX_LENGTH
)
from .validators import ReservedUsernameValidator


class User(AbstractUser):
    """Расширение для модели пользователя."""

    role = models.CharField(
        'Роль',
        max_length=ROLE_MAX_LENGTH,
        choices=UserRoles.choices,
        default=UserRoles.USER,
        help_text='Роль пользователя.'
    )
    bio = models.TextField(
        'Биография',
        blank=True,
    )
    username = models.CharField(
        'Имя пользователя',
        unique=True,
        max_length=USERNAME_MAX_LENGTH,
        validators=(
            UnicodeUsernameValidator(),
            ReservedUsernameValidator(),
        ),
        blank=False,
        null=False
    )
    email = models.EmailField(
        'Почта пользователя',
        unique=True,
        max_length=EMAIL_MAX_LENGTH,
        blank=False,
        null=False
    )

    @property
    def full_name(self):
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        return self.username

    def is_admin(self):
        return (
            self.is_superuser
            or self.role == UserRoles.ADMIN
        )

    def is_moderator(self):
        return self.role == UserRoles.MODERATOR
