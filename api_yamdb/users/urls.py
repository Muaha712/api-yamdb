from django.urls import include, path
from rest_framework import routers

from .views import UserEmailConfirmationView, TokenObtainConfirmationView


user_auth_router = routers.DefaultRouter()
user_auth_router.register(
    'signup', UserEmailConfirmationView, basename='user-signup'
)
user_auth_router.register(
    'token', TokenObtainConfirmationView, basename='user-obtain-token'
)

urlpatterns = [
    path('', include(user_auth_router.urls)),
]
