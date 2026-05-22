from rest_framework import serializers

from .constants import RESERVED_USERNAMES, USERNAME_MAX_LENGTH


def username_validator(value):
    """Валидатор на фильрацию зарерервированных имен пользователей."""
    if value in RESERVED_USERNAMES:
        raise serializers.ValidationError(
            f'Зарезервированного пользователь "{value}" нельзя использовать.'
        )


class UserEmailConfirmationSerializer(serializers.Serializer):
    """Сериалайзер запроса получения кода подтверждения через email."""

    username = serializers.CharField(
        required=True, max_length=USERNAME_MAX_LENGTH,
        validators=[username_validator]
    )
    email = serializers.EmailField(required=True)


class UserTokenObtainSerializer(serializers.Serializer):
    """Сериалайзер выдачи токена по коду подтверждения."""

    username = serializers.CharField(
        required=True, max_length=USERNAME_MAX_LENGTH,
        validators=[username_validator]
    )
    confirmation_code = serializers.UUIDField(required=True)
