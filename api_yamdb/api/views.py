from uuid import uuid4 as uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from rest_framework import (
    filters,
    mixins,
    permissions,
    status,
    views,
    viewsets,
)
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from reviews.models import Category, Comment, Genre, Review, Title

from .constants import RESERVED_USERNAMES
from .permissions import (
    IsAdministrator,
    IsAdministratorOrReadOnly,
    IsSupervisorOrReadOnly,
)
from .serializers import (
    CategorySerializer,
    CommentSerializer,
    GenreSerializer,
    ReviewSerializer,
    TitleCreateSerializer,
    TitleSerializer,
    UserEmailConfirmationSerializer,
    UserSerializer,
    UserTokenObtainSerializer,
)

User = get_user_model()


class CreateListDestroyViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Создание, получение списка и удаление объектов."""


class UserEmailConfirmationView(views.APIView):
    """Вьюшка для отправки кода подтверждения на email."""

    serializer_class = UserEmailConfirmationSerializer


class TokenObtainConfirmationView(views.APIView):
    """Вьюшка для получения токена по коду подтверждения."""

    serializer_class = UserTokenObtainSerializer


class UsersViewSet(viewsets.ModelViewSet):
    """Вьюсет для модели User."""

    lookup_field = 'username'
    lookup_url_kwarg = 'name'
    queryset = User.objects.all()
    permission_classes = (IsAdministrator,)
    http_method_names = ('get', 'post', 'patch', 'delete')
    serializer_class = UserSerializer
    pagination_class = LimitOffsetPagination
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

    queryset = Title.objects.annotate(rating=Avg('reviews__score'))
    serializer_class = TitleSerializer
    pagination_class = LimitOffsetPagination
    permission_classes = (IsAdministratorOrReadOnly,)
    http_method_names = ('get', 'post', 'patch', 'delete')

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
    filter_backends = (filters.SearchFilter,)
    search_fields = ('=name', '=slug')
    lookup_field = 'slug'
    permission_classes = (IsAdministratorOrReadOnly,)


class GenreViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с жанрами."""

    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter,)
    search_fields = ('=name', '=slug')
    lookup_field = 'slug'
    permission_classes = (IsAdministratorOrReadOnly,)


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet для отзывов."""

    serializer_class = ReviewSerializer
    permission_classes = (IsSupervisorOrReadOnly,)
    http_method_names = ('get', 'post', 'patch', 'delete')

    def get_queryset(self):
        title = get_object_or_404(
            Title,
            id=self.kwargs.get('title_id'),
        )
        return title.reviews.all()

    def perform_create(self, serializer):
        title = get_object_or_404(
            Title,
            id=self.kwargs.get('title_id'),
        )
        serializer.save(
            author=self.request.user,
            title=title,
        )


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet для комментариев."""

    serializer_class = CommentSerializer
    permission_classes = (IsSupervisorOrReadOnly,)
    http_method_names = ('get', 'post', 'patch', 'delete')

    def get_queryset(self):
        review = get_object_or_404(
            Review,
            id=self.kwargs.get('review_id'),
        )
        return review.comments.all()

    def perform_create(self, serializer):
        review = get_object_or_404(
            Review,
            id=self.kwargs.get('review_id'),
        )
        serializer.save(
            author=self.request.user,
            review=review,
        )
