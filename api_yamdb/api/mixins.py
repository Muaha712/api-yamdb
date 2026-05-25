from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

User = get_user_model()


class SerializerMixin:
    """
    Миксин для получения сериализатора, заданного в атрибуте вьюшке.
    """
    serializer_class = None

    def get_serializer(self, *args, **kwargs):
        assert self.serializer_class is not None, (
            f'"В {self.__class__.__name__}" должен быть определен сериалайзер.'
        )
        kwargs['context'] = {'request': self.request}
        return self.serializer_class(*args, **kwargs)


class UserConfirmationMixin:
    """
    Миксин подготовки входных данных для обработки проверочного кода.
    """

    def get_prepared_data(self, request):
        """
        Подготовка и получение данных для процесса аутентификации.

        Аргументы:
            request - класс Django HTTP запроса от клиента.

        Возвращает:
            Кортеж: объект пользователя и валидированные данные из POST.
        """
        assert 'get_serializer' in dir(self), (
            f'"В {self.__class__.__name__}" должен быть определен '
            'метод "get_serializer".'
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(
            User, username=serializer.validated_data.get('username')
        )
        return user, serializer.validated_data
