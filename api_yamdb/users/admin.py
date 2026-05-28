from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Админка для кастомной модели пользователей."""

    list_display = ('username', 'role', 'is_superuser', 'is_active', )
    list_filter = ('is_active', 'role', 'last_login', )
    readonly_fields = ('date_joined', 'last_login', )
    search_fields = ('username', )
    search_help_text = 'Поиск по имени пользователя.'

    fieldsets = UserAdmin.fieldsets + (
        (None, {
            'fields': ('role', 'bio', ),
        }),
    )
