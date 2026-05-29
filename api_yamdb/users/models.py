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
        help_text='Роль пользователя.'
    )
    bio = models.TextField(
        'Биография',
        blank=True,
        max_length=512,
        help_text='Биография пользователя. Максимум 512 символов.',
    )
    confirmation_code = models.UUIDField(
        'Код подтверждения',
        blank=True,
        null=True,
        editable=False,
        max_length=40,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['username'],
                name='unique_username'
            ),
            models.UniqueConstraint(
                fields=['email'],
                name='unique_email'
            ),
        ]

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
