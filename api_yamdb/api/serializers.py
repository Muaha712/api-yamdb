from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from reviews.models import Category, Genre, Title
from users.constants import UserRoles

from .constants import RESERVED_USERNAMES, USERNAME_REGEX

User = get_user_model()


def validate_username_reserved(value):
    """Валидатор имени пользователя по зарезервированным именам."""
    if value in RESERVED_USERNAMES:
        raise serializers.ValidationError(
            f'Зарезервированного пользователь "{value}" '
            'нельзя использовать.'
        )
    return value


class UserSerializer(serializers.ModelSerializer):
    """Сериалайзер для модели пользователя."""
    username = serializers.RegexField(
        regex=USERNAME_REGEX,
        required=True, max_length=150,
        validators=(
            validate_username_reserved,
            UniqueValidator(queryset=User.objects.all()),
        )
    )
    email = serializers.EmailField(
        required=True, max_length=254,
        validators=(UniqueValidator(queryset=User.objects.all()),)
    )
    role = serializers.ChoiceField(required=False, choices=UserRoles.CHOICES)

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name', 'bio', 'role',
        )


class UserEmailConfirmationSerializer(serializers.Serializer):
    """Сериалайзер запроса получения кода подтверждения через email."""
    username = serializers.RegexField(
        regex=USERNAME_REGEX,
        required=True, max_length=150,
        validators=(validate_username_reserved,)
    )
    email = serializers.EmailField(required=True, max_length=254)


class UserTokenObtainSerializer(serializers.Serializer):
    """Сериалайзер выдачи токена по коду подтверждения."""
    username = serializers.RegexField(
        regex=USERNAME_REGEX,
        required=True, max_length=150,
        validators=(validate_username_reserved,)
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
