from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model

User = get_user_model()


class UserConfirmationMixin:
    """
    Миксин подготовки данных для обработки проверочного кода.
    """
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(
            User, username=serializer.validated_data.get('username')
        )
        return self.code_confirm(user, serializer.validated_data)
