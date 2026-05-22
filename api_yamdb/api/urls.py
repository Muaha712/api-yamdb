from django.urls import include, path
from rest_framework import routers


api_v1_router = routers.DefaultRouter()
# Добавляем регистры

api_v1_urlpatterns = [
    path('', include(api_v1_router.urls)),
    path('auth/', include('users.urls')),
]

urlpatterns = [
    path('v1/', include(api_v1_urlpatterns)),
]
