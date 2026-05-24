from rest_framework import permissions


class IsAdministrator(permissions.BasePermission):
    """Проверяет, что пользователь аутентифицирован в роли 'admin'."""

    def has_permission(self, request, view):
        bool(
            request.user and request.user.is_authenticated and (
                request.user.is_superuser or request.user.role and (
                    request.user.role == 'admin'
                )
            )
        )
