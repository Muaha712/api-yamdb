from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import UserAccounts


@admin.register(UserAccounts)
class UserAccountsAdmin(UserAdmin):
    """Админка для кастомной модели пользователей."""

    list_display = ('username', 'role', 'is_superuser', 'is_active', )
    list_filter = ('is_active', 'role', 'last_login', )
    readonly_fields = ('date_joined', 'last_login', )
    search_fields = ('username', )
    search_help_text = 'Поиск по имени пользователя.'
    empty_value_display = '-пусто-'

    fieldsets = (
        ('Основная информация', {
            'fields': (
                'is_active', 'username', 'password', 'email',
                ('first_name', 'last_name',),
                'bio',
            ),
        }),
        ('Права доступа', {'fields': ('role', 'is_superuser', ), }),
        ('Даты', {'fields': ('last_login', 'date_joined', ), }),
    )
