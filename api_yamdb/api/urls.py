from django.urls import include, path
from rest_framework import routers

from .views import UsersViewSet


# Роутер для api_v1.

api_v1_router = routers.DefaultRouter()
api_v1_router.register('users', UsersViewSet, basename='users')


# URL паттерны приложения.

api_v1_urlpatterns = [
    path('', include(api_v1_router.urls)),
]

urlpatterns = [
    path('v1/', include(api_v1_urlpatterns)),
]
