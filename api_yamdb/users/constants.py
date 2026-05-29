class UserRoles: # textchoice Дима
    """Пользовательские роли."""

    ADMIN = 'admin'
    MODERATOR = 'moderator'
    USER = 'user'

    CHOICES = (
        (USER, 'Пользователь'),
        (MODERATOR, 'Модератор'),
        (ADMIN, 'Администратор'),
    )


ROLE_MAX_LENGTH = 96
USERNAME_MAX_LENGTH = 150
EMAIL_MAX_LENGTH = 254
