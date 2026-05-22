from django.urls import include, path
from rest_framework import routers

from .views import CommentViewSet, ReviewViewSet

api_v1_router = routers.DefaultRouter()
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

urlpatterns = [
    path('v1/', include(api_v1_router.urls)),
]
