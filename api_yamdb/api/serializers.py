from uuid import uuid4 as uuid
import re

from django.contrib.auth import get_user_model
from django.db.models import Case, Count, Q, When
from django.utils import timezone
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from reviews.models import Category, Comment, Genre, Review, Title
from users.constants import UserRoles

from .constants import RESERVED_USERNAMES, USERNAME_REGEX

User = get_user_model()

def validate_username(value):
    if value == 'me':
        raise serializers.ValidationError(
            'Использовать имя "me" запрещено.'
        )

    if len(value) > 150:
        raise serializers.ValidationError(
            'Username не может быть длиннее 150 символов.'
        )

    if not re.match(r'^[\w.@+-]+\Z', value):
        raise serializers.ValidationError(
            'Недопустимые символы в username.'
        )

    return value


class UsernameEmailValidators:
    """Валидаторы для имени пользователя и его email."""

    @staticmethod
    def validator_username(value):
        """Валидатор на имя пользователя."""
        if value in RESERVED_USERNAMES:
            raise serializers.ValidationError(
                f'Зарезервированного пользователь "{value}" '
                'нельзя использовать.'
            )
        return value

    @staticmethod
    def exist_username_or_email(username, email):
        """Проверяет в БД есть ли там запрошенные username или email."""
        result = User.objects.filter(
            Q(username=username) | Q(email=email)
        ).aggregate(
            username_exist=Count(Case(When(username=username, then=1))),
            email_exist=Count(Case(When(email=email, then=1))),
            both_exist=Count(
                Case(When(username=username, email=email, then=1))
            )
        )
        return not result['both_exist'] and (
            result['email_exist'] or result['username_exist']
        )


class UserSerializer(serializers.ModelSerializer):
    """Сериалайзер для модели пользователя."""

    username = serializers.RegexField(
        regex=USERNAME_REGEX,
        required=True,
        max_length=150,
        validators=(
            UsernameEmailValidators.validator_username,
            UniqueValidator(queryset=User.objects.all()),
        )
    )
    email = serializers.EmailField(
        required=True,
        max_length=254,
        validators=(UniqueValidator(queryset=User.objects.all()),)
    )
    role = serializers.ChoiceField(required=False, choices=UserRoles.CHOICES)

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'first_name',
            'last_name',
            'bio',
            'role',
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
    """Сериализатор запроса получения кода подтверждения."""

    username = serializers.CharField(
        max_length=150,
        validators=[validate_username],
    )

    email = serializers.EmailField(
        max_length=254,
    )

    def validate(self, data):
        email = data.get('email')
        username = data.get('username')

        if User.objects.filter(email=email).exclude(
            username=username
        ).exists():
            raise serializers.ValidationError(
                'Email уже используется.'
            )

        if User.objects.filter(username=username).exclude(
            email=email
        ).exists():
            raise serializers.ValidationError(
                'Username уже используется с другим email.'
            )

        return data


class UserTokenObtainSerializer(serializers.Serializer):
    """Сериализатор получения JWT токена."""

    username = serializers.CharField(required=True)
    confirmation_code = serializers.UUIDField(required=True)


class EmailConfirmationSerializer(serializers.Serializer):
    """Сериалайзер запроса получения кода подтверждения через email."""

    username = serializers.RegexField(
        regex=USERNAME_REGEX,
        required=True,
        max_length=150,
        validators=(UsernameEmailValidators.validator_username,)
    )
    email = serializers.EmailField(required=True, max_length=254)

    def validate(self, attrs):
        valid_data = super().validate(attrs)
        username = valid_data.get('username')
        email = valid_data.get('email')
        if UsernameEmailValidators.exist_username_or_email(username, email):
            raise serializers.ValidationError({'error': [
                f'Пользователь "{username}" или Email "{email}" '
                'уже зарегистрирован.'
            ]})
        return valid_data

    def generate_code(self, user_email):
        """Проверяет email, генерирует код."""
        email = self.validated_data.get('email')
        if user_email and user_email == email:
            return uuid()
        raise serializers.ValidationError({'email': [
            f'Запрошен невалидный email адрес "{email}".'
        ]})


class TokenObtainSerializer(serializers.Serializer):
    """Сериалайзер выдачи токена по коду подтверждения."""

    username = serializers.RegexField(
        regex=USERNAME_REGEX,
        required=True, max_length=150,
        validators=(UsernameEmailValidators.validator_username,)
    )
    confirmation_code = serializers.CharField(required=True)

    def confirm_code(self, user_code):
        """Проверка кода подтверждения."""
        return user_code and (
            str(user_code) == self.validated_data.get('confirmation_code')
        )


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для категорий."""

    class Meta:
        model = Category
        fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор для жанров."""

    class Meta:
        model = Genre
        fields = ('name', 'slug')


class TitleSerializer(serializers.ModelSerializer):
    """Сериализатор для чтения произведений."""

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


class TitleCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания и обновления произведений."""

    genre = serializers.SlugRelatedField(
        queryset=Genre.objects.all(),
        slug_field='slug',
        many=True,
    )
    category = serializers.SlugRelatedField(
        queryset=Category.objects.all(),
        slug_field='slug',
    )

    class Meta:
        model = Title
        fields = (
            'id',
            'name',
            'year',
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


class ReviewSerializer(serializers.ModelSerializer):
    """Сериализатор отзывов."""

    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True,
    )

    class Meta:
        model = Review
        fields = (
            'id',
            'text',
            'author',
            'score',
            'pub_date',
        )

    def validate(self, data):
        request = self.context.get('request')

        if request.method == 'POST':
            title_id = self.context['view'].kwargs.get('title_id')

            if Review.objects.filter(
                title_id=title_id,
                author=request.user,
            ).exists():
                raise serializers.ValidationError(
                    'Вы уже оставили отзыв.'
                )

        return data


class CommentSerializer(serializers.ModelSerializer):
    """Сериализатор комментариев."""

    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True,
    )

    class Meta:
        model = Comment
        fields = (
            'id',
            'text',
            'author',
            'pub_date',
        )
