from uuid import uuid4 as uuid

from django.contrib.auth import get_user_model
from django.db.models import Avg
# from django.core.mail import send_mail
from rest_framework import filters, permissions, status, views, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from reviews.models import Category, Genre, Title
from .constants import RESERVED_USERNAMES
from .mixins import UserConfirmationMixin
from .permissions import (
    IsAdministrator
)
from .serializers import (
    CategorySerializer,
    GenreSerializer,
    TitleSerializer,
    UserEmailConfirmationSerializer,
    UserSerializer,
    UserTokenObtainSerializer
)
from .viewsets import CreateListDestroyViewSet

User = get_user_model()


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
        super().perform_destroy(isinstance)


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
