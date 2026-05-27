from django.contrib.auth.models import AbstractUser
from django.db import models

from .constants import UserRoles


class User(AbstractUser):
    """Расширение для модели пользователя."""

    role = models.CharField(
        'Роль',
        max_length=96,
        choices=UserRoles.CHOICES,
        default=UserRoles.USER,
    )
    bio = models.TextField(
        'Биография', max_length=512, blank=True,
        help_text='Биография пользователя. Максимум 512 символов.',
    )
    confirmation_code = models.UUIDField(
        'Код подтверждения', editable=False, blank=True, null=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['username', 'email'],
                name='unique_username_email'
            )
        ]
