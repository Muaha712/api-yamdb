from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from django.db.models import Avg
from django.shortcuts import get_object_or_404

from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from reviews.models import Category, Comment, Genre, Review, Title
from .serializers import (
    CategorySerializer,
    CommentSerializer,
    EmailConfirmationSerializer,
    GenreSerializer,
    ReviewSerializer,
    TitleCreateSerializer,
    TitleSerializer,
    TokenObtainSerializer,
    UserSerializer,
)
from .constants import RESERVED_USERNAMES
from .permissions import (
    IsAdministrator,
    IsSupervisorOrReadOnly
)
from .viewsets import CreateListDestroyViewSet

User = get_user_model()


class IsAdminOrReadOnly(BasePermission):
    """Разрешает чтение всем, изменение только администратору."""

    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS
            or request.user.is_authenticated
            and (
                request.user.is_staff
                or request.user.is_superuser
                or getattr(request.user, 'role', None) == 'admin'
            )
        )


class IsAuthorModeratorAdminOrReadOnly(BasePermission):
    """Права автора, модератора или администратора."""

    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS
            or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        return (
            request.method in SAFE_METHODS
            or obj.author == request.user
            or request.user.is_staff
            or request.user.is_superuser
            or getattr(request.user, 'role', None) in (
                'admin',
                'moderator',
            )
        )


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
Здравствуйте, {user.full_name}!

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

    def is_special_user(self):
        return self.kwargs.get('name') in RESERVED_USERNAMES

    def get_object(self):
        if not self.is_special_user():
            return super().get_object()
        if not self.request.user.is_authenticated:
            raise PermissionDenied()
        return self.request.user

    def get_permissions(self):
        if self.is_special_user():
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        if self.is_special_user():
            raise self.http_method_not_allowed(self.request)
        super().perform_destroy(instance)


class TitleViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с произведениями."""

    queryset = Title.objects.annotate(
        rating=Avg('reviews__score')
    )
    serializer_class = TitleSerializer
    pagination_class = LimitOffsetPagination
    permission_classes = [IsAdminOrReadOnly]
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        queryset = self.queryset

        genre = self.request.query_params.get('genre')
        category = self.request.query_params.get('category')
        name = self.request.query_params.get('name')
        year = self.request.query_params.get('year')

        if genre:
            queryset = queryset.filter(genre__slug=genre)
        if category:
            queryset = queryset.filter(category__slug=category)
        if name:
            queryset = queryset.filter(name__icontains=name)
        if year:
            queryset = queryset.filter(year=year)

        return queryset

    def get_serializer_class(self):
        if self.action in ('create', 'partial_update'):
            return TitleCreateSerializer
        return TitleSerializer


class CategoryViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с категориями."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter, )
    search_fields = ('=name', '=slug')
    lookup_field = 'slug'
    permission_classes = [IsAdminOrReadOnly]


class GenreViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с жанрами."""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter, )
    search_fields = ('=name', '=slug')
    lookup_field = 'slug'
    permission_classes = [IsAdminOrReadOnly]


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet для отзывов."""

    serializer_class = ReviewSerializer
    permission_classes = [IsAuthorModeratorAdminOrReadOnly]

    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        title = get_object_or_404(
            Title,
            id=self.kwargs.get('title_id')
        )
        return title.reviews.all()

    def perform_create(self, serializer):
        title = get_object_or_404(
            Title,
            id=self.kwargs.get('title_id')
        )
        serializer.save(
            author=self.request.user,
            title=title,
        )


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet для комментариев."""

    serializer_class = CommentSerializer
    permission_classes = [IsAuthorModeratorAdminOrReadOnly]

    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        review = get_object_or_404(
            Review,
            id=self.kwargs.get('review_id')
        )
        return review.comments.all()

    def perform_create(self, serializer):
        review = get_object_or_404(
            Review,
            id=self.kwargs.get('review_id')
        )
        serializer.save(
            author=self.request.user,
            review=review,
        )
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = (IsSupervisorOrReadOnly,)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
