from django.urls import include, path
from rest_framework import routers

from .views import UserEmailConfirmationView, TokenObtainConfirmationView

api_v1_router = routers.DefaultRouter()
# Добавляем регистры

api_v1_auth_urlpatterns = [
    path('signup/', UserEmailConfirmationView.as_view(), name='user-signup'),
    path('token/', TokenObtainConfirmationView.as_view(), name='obtain-token'),
]

api_v1_urlpatterns = [
    path('auth/', include(api_v1_auth_urlpatterns)),
    path('', include(api_v1_router.urls)),
]

urlpatterns = [
    path('v1/', include(api_v1_urlpatterns)),
]
