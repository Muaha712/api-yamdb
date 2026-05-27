from django.urls import include, path
from rest_framework import routers

from .views import (
    AuthenticationViewSet,
    CategoryViewSet,
    CommentViewSet,
    ReviewViewSet
    GenreViewSet,
    TitleViewSet,
    TokenObtainConfirmationView,
    UserEmailConfirmationView,
    UsersViewSet
)

# Роутер для api_v1.
api_v1_router = routers.DefaultRouter()
api_v1_router.register('auth', AuthenticationViewSet, basename='auth')
api_v1_router.register('users', UsersViewSet, basename='users')
api_v1_router.register('titles', TitleViewSet, basename='titles')
api_v1_router.register('genres', GenreViewSet, basename='genres')
api_v1_router.register('categories', CategoryViewSet, basename='categories')
api_v1_router.register(
    r'reviews',
    ReviewViewSet,
    basename='reviews',
)
api_v1_router.register(
    r'comments',
    CommentViewSet,
    basename='comments',
)

# URL паттерны приложения.
api_v1_urlpatterns = [
    path('', include(api_v1_router.urls)),
]

urlpatterns = [
    path('v1/', include(api_v1_router.urls)),
]
