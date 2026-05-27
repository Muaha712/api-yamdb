from django.urls import include, path
from rest_framework import routers

from .views import (
    AuthenticationViewSet,
    CategoryViewSet,
    CommentViewSet,
    ReviewViewSet,
    GenreViewSet,
    TitleViewSet,
    TokenObtainConfirmationView,
    UserEmailConfirmationView,
    UsersViewSet,
    ReviewViewSet,
    CommentViewSet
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
    path('auth/', include(api_v1_auth_urlpatterns)),

    path(
        'titles/<int:title_id>/reviews/',
        ReviewViewSet.as_view({
            'get': 'list',
            'post': 'create',
        }),
    ),

    path(
        'titles/<int:title_id>/reviews/<int:pk>/',
        ReviewViewSet.as_view({
            'get': 'retrieve',
            'patch': 'partial_update',
            'delete': 'destroy',
        }),
    ),

    path(
        'titles/<int:title_id>/reviews/<int:review_id>/comments/',
        CommentViewSet.as_view({
            'get': 'list',
            'post': 'create',
        }),
    ),

    path(
        'titles/<int:title_id>/reviews/<int:review_id>/comments/<int:pk>/',
        CommentViewSet.as_view({
            'get': 'retrieve',
            'patch': 'partial_update',
            'delete': 'destroy',
        }),
    ),

    path('', include(api_v1_router.urls)),
]

urlpatterns = [
    path('v1/', include(api_v1_router.urls)),
]
