from uuid import uuid4 as uuid

from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.db.models import Avg
from rest_framework import filters, permissions, status, views, viewsets
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework.permissions import SAFE_METHODS, BasePermission

from reviews.models import (
    Category,
    Genre,
    Title,
    Review,
    Comment,
)
from .mixins import UserConfirmationMixin
from .serializers import (
    CategorySerializer,
    GenreSerializer,
    TitleSerializer,
    UserEmailConfirmationSerializer,
    UserSerializer,
    UserTokenObtainSerializer,
    TitleCreateSerializer,
    ReviewSerializer,
    CommentSerializer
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


class UserEmailConfirmationView(UserConfirmationMixin, views.APIView):
    """Вьюшка для отправки кода подтверждения на email."""
    serializer_class = UserEmailConfirmationSerializer

    def post(self, request):
        user, data = self.get_prepared_data(request)
        if user.email and user.email == data.get('email', None):
            user.confirmation_code = uuid()
            user.save()

            print(
                f'Для пользователя "{str(user)}" '
                f'код подтверждения будет "{str(user.confirmation_code)}"'
            )

            return Response(
                data, status=status.HTTP_200_OK
            )
        return Response({
            'email': [
                f'"{data.get('email', '-пусто-')}" не пренадлежит '
                f'пользователю "{user.username}".'
            ]
        }, status=status.HTTP_400_BAD_REQUEST)


class TokenObtainConfirmationView(UserConfirmationMixin, views.APIView):
    """Вьюшка для получения токена по коду подтверждения."""
    serializer_class = UserTokenObtainSerializer

    def post(self, request):
        user, data = self.get_prepared_data(request)
        if user.confirmation_code and (
            data.get('confirmation_code', None) == user.confirmation_code
        ):
            return Response({
                'token': str(AccessToken.for_user(user))
            }, status=status.HTTP_200_OK)
        return Response({
            'confirmation_code': ['Невалидный проверочный код.']
        }, status=status.HTTP_400_BAD_REQUEST)


class UsersViewSet(viewsets.ModelViewSet):
    """Вьюсет для модели User."""
    lookup_field = 'username'
    queryset = User.objects.all()

    authentication_classes = []  # Заглушка на доступ без аутентификации.
    permission_classes = [permissions.AllowAny]  # Заглушка для всех.

    serializer_class = UserSerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter,)
    search_fields = ('=username',)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        deleted_user = self.get_serializer(instance).data
        self.perform_destroy(instance)
        return Response(deleted_user, status=status.HTTP_200_OK)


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
