from django.contrib.auth import get_user_model
from django.contrib.auth.validators import UnicodeUsernameValidator
from rest_framework import serializers

from reviews.models import Category, Comment, Genre, Review, Title
from users.constants import MAX_LENGTH_EMAIL, MAX_LENGTH_USERNAME
from users.validators import ReservedUsernameValidator

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериалайзер для модели пользователя."""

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
        max_length=MAX_LENGTH_EMAIL,
    )

    def validate_username(self, value):
        if self.instance and self.instance.username == value:
            return value

        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('Username уже используется.')

        return value

    def validate_email(self, value):
        queryset_by_email = User.objects.filter(email=value)

        if self.instance:
            # Update existing user.
            if queryset_by_email.exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Email уже используется")

        else:
            # Create new user.
            if queryset_by_email.exists():
                raise serializers.ValidationError("Email уже используется")

        return value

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
        max_length=MAX_LENGTH_EMAIL,
    )

    def validate(self, attrs):
        username = attrs.get('username')
        email = attrs.get('email')

        user_by_username = User.objects.filter(username=username).first()
        user_by_email = User.objects.filter(email=email).first()

        if user_by_email != user_by_username:
            error = {}

            if user_by_username is not None:
                error['username'] = ['Имя пользователя уже занято.']

            if user_by_email is not None:
                error['email'] = ['Email уже используется.']

            raise serializers.ValidationError(error)

        return attrs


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
        allow_empty=False,
    )
    category = serializers.SlugRelatedField(
        queryset=Category.objects.all(),
        slug_field='slug',
    )

    rating = serializers.IntegerField(
        read_only=True,
        default=None
    )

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

    def to_representation(self, instance):
        """Возвращает данные в виде словаря."""
        return TitleSerializer(instance, context=self.context).data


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
