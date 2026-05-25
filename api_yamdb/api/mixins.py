from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

User = get_user_model()


class UserConfirmationMixin:
    """
    Миксин подготовки входных данных для обработки проверочного кода.
    """
    serializer_class = None

    def get_prepared_data(self, request):
        """
        Подготовка данных для процесса аутентификации.

        Аргументы:
            request - класс Django HTTP запроса от клиента.

        Возвращает:
            Кортеж: объект пользователя и валидированные данные из POST.
        """
        assert self.serializer_class is not None, (
            f'"В {self.__class__.__name__}" должен быть определен '
            'аттрибут "serializer_class".'
        )
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(
            User, username=serializer.validated_data.get('username')
        )
        return user, serializer.validated_data
