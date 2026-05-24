from django.urls import path

from .views import UserEmailConfirmationView, TokenObtainConfirmationView

urlpatterns = [
    path('signup/', UserEmailConfirmationView.as_view(), name='user-signup'),
    path('token/', TokenObtainConfirmationView.as_view(), name='obtain-token'),
]
