import re

from rest_framework import serializers

from .constants import (
    RESERVED_USERNAMES, USERNAME_MAX_LENGTH, EMAIL_MAX_LENGTH
)


def validator_username(value):
    """Валидатор на имя пользователя."""
    if value in RESERVED_USERNAMES:
        raise serializers.ValidationError(
            f'Зарезервированного пользователь "{value}" '
            'нельзя использовать.'
        )
    if not re.match('^[\\w.@+-]+\\Z', value):
        raise serializers.ValidationError(
            'Имя пользователь может содержать только '
            'буквы, цифры, точку, _, @, +, -.'
        )


class UserEmailConfirmationSerializer(serializers.Serializer):
    """Сериалайзер запроса получения кода подтверждения через email."""

    username = serializers.CharField(
        required=True, max_length=USERNAME_MAX_LENGTH,
        validators=(validator_username,)
    )
    email = serializers.EmailField(required=True, max_length=EMAIL_MAX_LENGTH)


class UserTokenObtainSerializer(serializers.Serializer):
    """Сериалайзер выдачи токена по коду подтверждения."""

    username = serializers.CharField(
        required=True, max_length=USERNAME_MAX_LENGTH,
        validators=(validator_username,)
    )
    confirmation_code = serializers.UUIDField(required=True)
