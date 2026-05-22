from django.contrib.auth import get_user_model
from rest_framework import filters, permissions, status, viewsets
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response

from .serializers import UserSerializer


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
