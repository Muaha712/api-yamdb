from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from reviews.models import Category, Genre, Review, Title
from .permissions import (IsAdministrator, IsAdministratorOrReadOnly,
                          IsSupervisorOrReadOnly)
from .viewsets import CreateListDestroyViewSet
from .serializers import (CategorySerializer, CommentSerializer,
                          EmailConfirmationSerializer, GenreSerializer,
                          ReviewSerializer, TitleCreateSerializer,
                          TitleSerializer, TokenObtainSerializer,
                          UserSerializer)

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
        self._send_email_message(
            user,
            default_token_generator.make_token(user)
        )
        return Response(serializer.data)

    @action(methods=['post'], detail=False)
    def token(self, request):
        """Запрос токена по коду подтверждения."""

        serializer = self.get_serializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(
            User,
            username=serializer.validated_data.get('username')
        )
        if not default_token_generator.check_token(
            user,
            serializer.validated_data.get('confirmation_code')
        ):
            return Response({
                'confirmation_code': ['Невалидный код']},
                status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'token': str(AccessToken.for_user(user))
        })

    def _send_email_message(self, user, code):
        return send_mail(
            subject='Код подтверждения от YamDb.',
            from_email=None,
            recipient_list=[user.email],
            fail_silently=True,
            message=f"""
Здравствуйте, {user.full_name}!

Ваш код подтверждения для получения токена: {code}
Код действует, пока не будет обновлен повторно.
Полученный по нему токен будет действовать: \
{(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].days)} дней.

Если вы не запрашивали этот код, просто проигнорируйте письмо.
            """,
        )  # Дима


class UsersViewSet(viewsets.ModelViewSet):  # Дима
    """Вьюсет для модели User."""

    lookup_field = 'username'
    lookup_url_kwarg = 'name'
    queryset = User.objects.all()
    permission_classes = (IsAdministrator,)
    http_method_names = ('get', 'post', 'patch', 'delete')
    serializer_class = UserSerializer
    filter_backends = (filters.SearchFilter,)
    search_fields = ('=username',)

    @action(
        methods=['get', 'patch'],
        permission_classes=[permissions.IsAuthenticated],
        detail=False
    )
    def me(self, request, *args, **kwargs):
        user = request.user
        if request.method.lower() != 'patch':
            return Response(self.get_serializer(user).data)

        data = request.data.copy()
        data.pop('role', None)
        serializer = self.get_serializer(
            user,
            data=data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class TitleViewSet(viewsets.ModelViewSet):  # Мухаммед
    """ViewSet для работы с произведениями."""

    queryset = Title.objects.all()
    serializer_class = TitleSerializer
    permission_classes = (IsAdministratorOrReadOnly,)
    http_method_names = ('get', 'post', 'patch', 'delete')

    def get_queryset(self):
        queryset = Title.objects.annotate(
            rating=Avg('reviews__score')
        ).prefetch_related(
            'genre'
        ).select_related(
            'category'
        )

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

        return queryset.all()

    def get_serializer_class(self):
        if self.action in ('create', 'partial_update'):
            return TitleCreateSerializer
        return TitleSerializer


class CategoryViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с категориями."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = (filters.SearchFilter,)
    search_fields = ('=name', '=slug')
    lookup_field = 'slug'
    permission_classes = (IsAdministratorOrReadOnly,)


class GenreViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с жанрами."""

    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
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
        return self.get_title_object().reviews.all()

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
        return self.get_review_object().comments.all()

    def perform_create(self, serializer):
        serializer.save(
            author=self.request.user,
            review=self.get_review_object(),
        )
