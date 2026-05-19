from django.contrib.auth.models import AbstractUser
from django.db import models


class UserAccounts(AbstractUser):
    """Расширение для модели пользователя."""

    class UserRole(models.TextChoices):
        """Пользовательские роли для прав доступа."""

        ADMIN = 'admin', 'Администратор'
        MODERATOR = 'moderator', 'Модератор'
        USER = 'user', 'Пользователь'

    role = models.CharField(
        'Роль',
        max_length=32,
        choices=UserRole.choices,
        blank=False, null=False,
    )
    bio = models.TextField(
        'Биография', max_length=500, blank=True,
        help_text='Биография пользователя. Максимум 500 символов.',
    )

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.UserRole.ADMIN
        elif not self.role:
            self.role = self.UserRole.USER
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username
