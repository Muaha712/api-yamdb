from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/', include('api.urls')),
    path('api/v1/', include('reviews.urls')),

    path('api/v1/auth/jwt/create/', TokenObtainPairView.as_view()),
    path('api/v1/auth/jwt/refresh/', TokenRefreshView.as_view()),
    path('api/v1/auth/jwt/verify/', TokenVerifyView.as_view()),
]
