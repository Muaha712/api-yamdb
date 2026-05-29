from django.contrib.auth import get_user_model
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db.models import Case, Count, Q, When
from rest_framework import serializers

from reviews.models import Category, Comment, Genre, Review, Title
from users.validators import ReservedUsernameValidator
from .constants import MAX_LENGTH_USERNAME

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериалайзер для модели пользователя."""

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


class EmailConfirmationSerializer(serializers.Serializer):
    """Сериалайзер запроса получения кода подтверждения через email."""

    username = serializers.CharField(
        required=True,
        max_length=MAX_LENGTH_USERNAME,
        validators=(
            UnicodeUsernameValidator(),
            ReservedUsernameValidator(),
        ),
    )
    email = serializers.EmailField(
        required=True,
        max_length=254,
    )

    def validate(self, attrs):
        valid_data = super().validate(attrs)
        username_by_email = User.objects.filter(
            email=valid_data.get('email')
        ).first()
        username_by_username = User.objects.filter(
            username=valid_data.get('username')
        ).first()

        if username_by_email != username_by_username:
            error_msg = {}
            if username_by_email is not None:
                error_msg['email'] = 'Извините, запрошенный email занят.'
            if username_by_username is not None:
                error_msg['username'] = 'Извините, имя пользователя занято.'
            raise serializers.ValidationError(error_msg)

        return valid_data


class TokenObtainSerializer(serializers.Serializer):
    """Сериалайзер выдачи токена по коду подтверждения."""

    username = serializers.CharField(
        required=True,
        max_length=MAX_LENGTH_USERNAME,
        validators=(
            UnicodeUsernameValidator(),
            ReservedUsernameValidator(),
        ),
    )
    confirmation_code = serializers.CharField(required=True)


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


# Мухаммед
class TitleSerializer(serializers.ModelSerializer):
    """Сериализатор для чтения произведений."""

    rating = serializers.IntegerField(read_only=True, default=None)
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
