from django.contrib.auth import get_user_model
from rest_framework import serializers

from users.constants import UserRoles

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериалайзер для модели пользователя."""

    username = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    role = serializers.ChoiceField(choices=UserRoles.CHOICES)

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name', 'bio', 'role',
        )

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                f'Пользователь с именем "{value}" уже существует.'
            )
        return value
