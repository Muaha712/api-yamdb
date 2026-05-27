from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db.models import Avg
from django.shortcuts import get_object_or_404

from rest_framework import filters, permissions, status, views, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.decorators import action
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from reviews.models import Category, Genre, Title, Comment, Review
from .constants import RESERVED_USERNAMES
from .mixins import UserConfirmationMixin
from .permissions import (
    IsAdministrator
)
from .serializers import (
    CategorySerializer,
    EmailConfirmationSerializer,
    GenreSerializer,
    TitleSerializer,
    TokenObtainSerializer,
    UserSerializer,
    CommentSerializer,
    ReviewSerializer
)
from .viewsets import CreateListDestroyViewSet

User = get_user_model()


class AuthenticationViewSet(viewsets.GenericViewSet):
    """Аутентификация и регистрация пользователя."""
    permission_classes = (permissions.AllowAny,)
    http_method_names = ('post',)
    serializers_classes = {
        'signup': EmailConfirmationSerializer,
        'token': TokenObtainSerializer,
    }

    def get_serializer_class(self):
        return self.serializers_classes.get(self.action)

    @action(methods=['post'], detail=False)
    def signup(self, request):
        """Запрос кода потверждения."""
        serializer = self.get_serializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        user, _ = User.objects.get_or_create(
            username=serializer.validated_data.get('username'),
            defaults={'email': serializer.validated_data.get('email')}
        )
        user.confirmation_code = serializer.generate_code(user.email)
        self._send_email_message(user)
        user.save()
        return Response(serializer.validated_data)

    @action(methods=['post'], detail=False)
    def token(self, request):
        """Запрос токена по коду подтверждения."""
        serializer = self.get_serializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(
            User, username=serializer.validated_data.get('username')
        )
        if serializer.confirm_code(user.confirmation_code):
            return Response({'token': str(AccessToken.for_user(user))})
        return Response({'confirmation_code': [
            f'"{serializer.validated_data.get('confirmation_code', '-')}" '
            f'не пренадлежит пользователю "{user.username}".'
        ]}, status=status.HTTP_400_BAD_REQUEST)

    def _send_email_message(self, user):
        return send_mail(
            subject='Код подтверждения от YamDb.',
            from_email=None,
            recipient_list=[user.email],
            fail_silently=True,
            message=f"""
Здравствуйте, {user.username}!

Ваш код подтверждения для получения токена: {user.confirmation_code}
Код действует, пока не будет обновлен повторно.
Полученный по нему токен будет действовать: \
{(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].days)} дней.

Если вы не запрашивали этот код, просто проигнорируйте письмо.
            """,
        )


class UsersViewSet(viewsets.ModelViewSet):
    """Вьюсет для модели User."""
    lookup_field = 'username'
    lookup_url_kwarg = 'name'

    queryset = User.objects.all()
    permission_classes = (IsAdministrator,)
    http_method_names = ('get', 'post', 'patch', 'delete',)

    serializer_class = UserSerializer
    filter_backends = (filters.SearchFilter,)
    search_fields = ('=username',)

    def is_special_users(self):
        return self.kwargs.get('name') in RESERVED_USERNAMES

    def get_object(self):
        if not self.is_special_users():
            return super().get_object()
        if not self.request.user.is_authenticated:
            raise PermissionDenied()
        return self.request.user

    def get_permissions(self):
        if self.is_special_users():
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        if self.is_special_users():
            raise self.http_method_not_allowed(self.request)
        super().perform_destroy(instance)


class TitleViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с произведениями."""
    queryset = Title.objects.annotate(rating=Avg('reviews__score')).all()
    serializer_class = TitleSerializer
    pagination_class = LimitOffsetPagination
    permission_classes = []


class CategoryViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с категориями."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter, )
    search_fields = ('=name', '=slug')
    permission_classes = []


class GenreViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с жанрами."""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter, )
    search_fields = ('=name', '=slug')
    permission_classes = []

class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet для отзывов."""

    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet для комментариев."""

    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
