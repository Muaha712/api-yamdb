import re

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers

from reviews.models import Category, Genre, Title
from users.constants import UserRoles

from .constants import (
    RESERVED_USERNAMES, USERNAME_MAX_LENGTH, EMAIL_MAX_LENGTH
)

User = get_user_model()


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


class UserSerializer(serializers.ModelSerializer):
    """Сериалайзер для модели пользователя."""
    username = serializers.CharField(
        required=True, max_length=150,
        validators=(validator_username,)
    )
    email = serializers.EmailField(required=True, max_length=254)
    role = serializers.ChoiceField(required=False, choices=UserRoles.CHOICES)

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name', 'bio', 'role',
        )
        extra_kwargs = {
            'first_name': {'max_length': 150},
            'last_name': {'max_length': 150},
        }

    def update(self, instance, validated_data):
        if instance.role != UserRoles.ADMIN:
            validated_data.pop('role', None)
        return super().update(instance, validated_data)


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


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для категорий."""

    class Meta:
        model = Category
        fields = ('name', 'slug')
        read_only_fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор для жанров."""

    class Meta:
        model = Genre
        fields = ('name', 'slug')
        read_only_fields = ('name', 'slug')


class TitleSerializer(serializers.ModelSerializer):
    """Сериализатор для произведений."""
    rating = serializers.IntegerField(read_only=True)
    genre = GenreSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Title
        fields = (
            'id',
            'name',
            'year',
            'rating',
            'description',
            'genre',
            'category',
        )

    def validate_year(self, value):
        if value > timezone.now().year:
            raise serializers.ValidationError(
                'Год не может быть больше текущего.'
            )
        return value
