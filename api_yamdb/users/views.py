from abc import ABC, abstractmethod
from uuid import uuid4 as uuid

from django.contrib.auth import get_user_model
# from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from .serializers import (
    UserEmailConfirmationSerializer, UserTokenObtainSerializer
)


User = get_user_model()


class UserConfirmationMixin(ABC):
    """
    Миксин подготовки данных для обработки проверочного кода.
    """

    @abstractmethod
    def code_confirm(self, user, data):
        pass

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(
            User, username=serializer.validated_data.get('username')
        )
        return self.code_confirm(user, serializer.validated_data)


class UserEmailConfirmationView(
    UserConfirmationMixin, viewsets.GenericViewSet
):
    """Вьюшка для отправки кода подтверждения на email."""

    serializer_class = UserEmailConfirmationSerializer

    def code_confirm(self, user, data):
        if user.email != data.get('email'):
            return Response({
                'email': [
                    f'"{data.get('email')}" не пренадлежит '
                    f'пользователю "{user.username}".'
                ]
            }, status=status.HTTP_400_BAD_REQUEST)
        user.confirmation_code = uuid()
        user.save()

        print(
            f'Для пользователя "{str(user)}" '
            f'код подтверждения будет "{str(user.confirmation_code)}"'
        )

        return Response(
            data, status=status.HTTP_200_OK
        )


class TokenObtainConfirmationView(
    UserConfirmationMixin, viewsets.GenericViewSet
):
    """Вьюшка для получения токена по коду подтверждения."""

    serializer_class = UserTokenObtainSerializer

    def code_confirm(self, user, data):
        if data.get('confirmation_code') == user.confirmation_code:
            return Response({
                'token': str(AccessToken.for_user(user))
            }, status=status.HTTP_200_OK)
        return Response({
            'confirmation_code': ['Невалидный проверочный код.']
        }, status=status.HTTP_400_BAD_REQUEST)
