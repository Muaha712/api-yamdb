from uuid import uuid4 as uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from rest_framework import filters, permissions, status, views, viewsets
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from reviews.models import Category, Genre, Title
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


class UserEmailConfirmationView(views.APIView):
    """Вьюшка для отправки кода подтверждения на email."""
    permission_classes = (permissions.AllowAny,)

    def send_email_message(self, user):
        return send_mail(
            subject='Код подтверждения от YamDb.',
            from_email=None,
            recipient_list=[user.email],
            fail_silently=True,
            message=f"""
Здравствуйте, {user.username}!

Ваш код подтверждения для получения токена: {user.confirmation_code}
Код действует, пока не будет обновлен повторно.
Полученный по нему токен будет действовать:
    {settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME']}.

Если вы не запрашивали этот код, просто проигнорируйте письмо.
            """,
        )

    def post(self, request):
        serializer = UserEmailConfirmationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data
        user, _ = User.objects.get_or_create(
            username=validated_data.get('username'),
            defaults={
                'email': validated_data.get('email')
            }
        )
        if user.email and user.email == validated_data.get('email'):
            user.confirmation_code = uuid()
            if self.send_email_message(user):
                user.save()
                return Response(validated_data, status=status.HTTP_200_OK)

            return Response({'error': (
                f'Ошибка отправки письма на почту "{user.email}". '
                'Попробуйте запросить код подтверждения позже.'
            )}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        return Response({
            'email': [
                f'"{validated_data.get('email', '-пусто-')}" не пренадлежит '
                f'пользователю "{user.username}".'
            ]
        }, status=status.HTTP_400_BAD_REQUEST)


class TokenObtainConfirmationView(views.APIView):
    """Вьюшка для получения токена по коду подтверждения."""
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        serializer = UserTokenObtainSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data
        user = get_object_or_404(
            User, username=validated_data.get('username')
        )
        if user.confirmation_code and (
            user.confirmation_code == validated_data.get('confirmation_code')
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
