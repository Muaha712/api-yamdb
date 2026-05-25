from django.contrib.auth import get_user_model
from rest_framework import filters, permissions, status, viewsets
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response

from reviews.models import Category, Genre, Title
from .serializers import (
    CategorySerializer,
    GenreSerializer,
    TitleSerializer,
    UserSerializer,
)
from .viewsets import CreateListDestroyViewSet

User = get_user_model()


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
    queryset = Title.objects.all()
    serializer_class = TitleSerializer
    pagination_class = LimitOffsetPagination
    permission_classes = ...


class CategoryViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с категориями."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter, )
    search_fields = ('=name', '=slug')
    permission_classes = ...


class GenreViewSet(CreateListDestroyViewSet):
    """ViewSet для работы с жанрами."""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    pagination_class = LimitOffsetPagination
    filter_backends = (filters.SearchFilter, )
    search_fields = ('=name', '=slug')
    permission_classes = ...
