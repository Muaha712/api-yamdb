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
