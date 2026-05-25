from rest_framework import permissions

METHODS_FOR_CHANGE = ('PATCH', 'PUT', 'DELETE',)


# Category & gendre & titles
class IsAdministratorOrReadOnly(permissions.BasePermission):
    """Чтение всем, изменение только пользователю в роли Администратора."""
    def has_permission(self, request, view, obj):
        return bool(
            request.method in permissions.SAFE_METHODS or (
                request.user and request.user.is_authenticated and (
                    request.user.is_superuser or (
                        request.user.role and request.user.role == 'admin'
                    )
                )
            )
        )


# review & comments
class IsSupervisorOrReadOnly(permissions.IsAuthenticatedOrReadOnly):
    """
    Чтение всем, добавление любому аутентифицированному пользователю,
    а изменить/удалить только Автору, Администратору и Модератору.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in METHODS_FOR_CHANGE:
            return bool(request.user.is_superuser or (
                request.user == obj.author or request.user.role and (
                    request.user.role == 'admin' or (
                        request.user.role == 'moderator'
                    )
                )
            ))
        return True


# users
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