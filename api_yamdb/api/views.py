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
    TokenObtainSerializer,
    UserEmailConfirmationSerializer,
    UserSerializer,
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
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data.get('username')
        email = serializer.validated_data.get('email')

        user, _ = User.objects.get_or_create(
            username=username,
            defaults={'email': email},
        )

        user.confirmation_code = uuid()
        user.save()

        send_mail(
            subject='Код подтверждения от YamDb',
            message=f'Ваш код подтверждения: {user.confirmation_code}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True,
        )

        return Response(serializer.data, status=status.HTTP_200_OK)


class TokenObtainConfirmationView(views.APIView):
    """Вьюшка для получения токена по коду подтверждения."""

    serializer_class = TokenObtainSerializer
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data.get('username')
        confirmation_code = serializer.validated_data.get(
            'confirmation_code'
        )

        user = get_object_or_404(User, username=username)

        if str(user.confirmation_code) != str(confirmation_code):
            return Response(
                {'confirmation_code': 'Неверный код подтверждения'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        token = AccessToken.for_user(user)

        return Response(
            {'token': str(token)},
            status=status.HTTP_200_OK,
        )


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

    def is_special_user(self):
        return self.kwargs.get('name') in RESERVED_USERNAMES

    def get_object(self):
        if not self.is_special_user():
            return super().get_object()

        if not self.request.user.is_authenticated:
            raise permissions.PermissionDenied()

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

    def get_title_object(self):
        return get_object_or_404(
            Title,
            id=self.kwargs.get('title_id'),
        )

    def get_queryset(self):
        return Review.objects.filter(
            title=self.get_title_object()
        ).all()

    def perform_create(self, serializer):
        serializer.save(
            author=self.request.user,
            title=self.get_title_object(),
        )


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet для комментариев."""

    serializer_class = CommentSerializer
    permission_classes = (IsSupervisorOrReadOnly,)
    http_method_names = ('get', 'post', 'patch', 'delete')

    def get_review_object(self):
        return get_object_or_404(
            Review,
            id=self.kwargs.get('review_id'),
            title=self.kwargs.get('title_id'),
        )

    def get_queryset(self):
        return Comment.objects.filter(
            review=self.get_review_object()
        ).all()

    def perform_create(self, serializer):
        serializer.save(
            author=self.request.user,
            review=self.get_review_object(),
        )
