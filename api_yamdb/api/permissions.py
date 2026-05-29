from rest_framework import permissions

from users.constants import UserRoles


class IsAdministrator(permissions.BasePermission):
    """Проверяет, что пользователь является администратором."""

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.is_superuser
                or getattr(request.user, 'role', None) == UserRoles.ADMIN
            )
        )

    # def is_admin() - Дима


class IsAdministratorOrReadOnly(permissions.BasePermission):
    """Чтение всем, изменение только администратору."""

    def has_permission(self, request, view):
        return (
            request.method in permissions.SAFE_METHODS
            or (
                request.user.is_authenticated
                and (
                    request.user.is_superuser
                    or getattr(request.user, 'role', None) == UserRoles.ADMIN
                )
            )
        )


class IsSupervisorOrReadOnly(permissions.BasePermission):
    """Чтение всем, изменение автору, админу или модератору."""

    def has_permission(self, request, view):
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_superuser
            or getattr(request.user, 'role', None) in (
                UserRoles.ADMIN,
                UserRoles.MODERATOR,
            )
            or obj.author == request.user
        )
