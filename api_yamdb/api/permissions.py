from rest_framework import permissions

from users.constants import UserRoles

METHODS_FOR_CHANGE = ('PATCH', 'PUT', 'DELETE',)


# User managment
class IsAdministrator(permissions.BasePermission):
    """Проверяет, что пользователь аутентифицирован в роли 'admin'."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (
            request.user.is_superuser or request.user.role and (
                request.user.role == UserRoles.ADMIN
            )
        ))


# Category & gendre & titles
class IsAdministratorOrReadOnly(IsAdministrator):
    """Чтение всем, изменение только пользователю в роли Администратора."""
    def has_permission(self, request, view):
        return bool(request.method in permissions.SAFE_METHODS or (
            super().has_permission(request, view)
        ))


# review & comments
class IsSupervisorOrReadOnly(permissions.IsAuthenticatedOrReadOnly):
    """
    Чтение всем, добавление любому аутентифицированному пользователю,
    а изменить/удалить только Автору, Администратору и Модератору.
    """
    def has_object_permission(self, request, view, obj):
        if request.method not in METHODS_FOR_CHANGE:
            return True
        return bool(request.user.is_superuser or (
            request.user == obj.author or request.user.role and (
                request.user.role == UserRoles.ADMIN or (
                    request.user.role == UserRoles.MODERATOR
                )
            )
        ))
