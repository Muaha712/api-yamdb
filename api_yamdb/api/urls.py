from django.urls import include, path
from rest_framework import routers

from .views import (
    CategoryViewSet,
    GenreViewSet,
    TitleViewSet,
    TokenObtainConfirmationView,
    UserEmailConfirmationView,
    UsersViewSet,
)

# Роутер для api_v1.
api_v1_router = routers.DefaultRouter()
api_v1_router.register('users', UsersViewSet, basename='users')
api_v1_router.register('titles', TitleViewSet, basename='titles')
api_v1_router.register('genres', GenreViewSet, basename='genres')
api_v1_router.register('categories', CategoryViewSet, basename='categories')

# URL паттерны для JWT.
api_v1_auth_urlpatterns = [
    path('signup/', UserEmailConfirmationView.as_view(), name='user-signup'),
    path('token/', TokenObtainConfirmationView.as_view(), name='obtain-token'),
]

# URL паттерны приложения.
api_v1_urlpatterns = [
    path('auth/', include(api_v1_auth_urlpatterns)),
    path('', include(api_v1_router.urls)),
]

urlpatterns = [
    path('v1/', include(api_v1_urlpatterns)),
]
