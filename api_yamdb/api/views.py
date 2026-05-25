from uuid import uuid4 as uuid

# from django.core.mail import send_mail
from rest_framework import status, views
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from .mixins import SerializerMixin, UserConfirmationMixin
from .serializers import (
    UserEmailConfirmationSerializer,
    UserTokenObtainSerializer
)


class UserEmailConfirmationView(
    SerializerMixin,
    UserConfirmationMixin,
    views.APIView
):
    """Вьюшка для отправки кода подтверждения на email."""
    serializer_class = UserEmailConfirmationSerializer

    def post(self, request):
        user, data = self.get_prepared_data(request)
        if user.email and user.email == data.get('email', None):
            user.confirmation_code = uuid()
            user.save()

            print(
                f'Для пользователя "{str(user)}" '
                f'код подтверждения будет "{str(user.confirmation_code)}"'
            )

            return Response(
                data, status=status.HTTP_200_OK
            )
        return Response({
            'email': [
                f'"{data.get('email', '-пусто-')}" не пренадлежит '
                f'пользователю "{user.username}".'
            ]
        }, status=status.HTTP_400_BAD_REQUEST)


class TokenObtainConfirmationView(
    SerializerMixin,
    UserConfirmationMixin,
    views.APIView
):
    """Вьюшка для получения токена по коду подтверждения."""
    serializer_class = UserTokenObtainSerializer

    def post(self, request):
        user, data = self.get_prepared_data(request)
        if user.confirmation_code and (
            data.get('confirmation_code', None) == user.confirmation_code
        ):
            return Response({
                'token': str(AccessToken.for_user(user))
            }, status=status.HTTP_200_OK)
        return Response({
            'confirmation_code': ['Невалидный проверочный код.']
        }, status=status.HTTP_400_BAD_REQUEST)
