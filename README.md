# API YaMDb

API YaMDb — учебный проект на Django REST Framework для работы с произведениями, категориями, жанрами, отзывами, комментариями и рейтингами.

## Возможности проекта

- регистрация и работа с пользователями;
- JWT-аутентификация;
- просмотр произведений;
- работа с категориями и жанрами;
- создание отзывов к произведениям;
- создание комментариев к отзывам;
- автоматический подсчёт рейтинга произведений на основе оценок пользователей;
- фильтрация и поиск по API;
- пагинация результатов;
- работа с правами доступа.

## Технологии

- Python
- Django
- Django REST Framework
- Simple JWT
- SQLite
- Git

## Установка и запуск

Клонировать репозиторий:

```bash
git clone https://github.com/Muaha712/api-yamdb.git
cd api-yamdb/api_yamdb
```

Создать и активировать виртуальное окружение:

```bash
python -m venv venv
source venv/Scripts/activate
```

Установить зависимости:

```bash
pip install -r ../requirements.txt
```

Выполнить миграции:

```bash
python manage.py migrate
```

Импортировать данные из .csv:

```bash
python manage.py load_csv
```

Запустить сервер:

```bash
python manage.py runserver
```

## Основные эндпоинты

```text
/api/v1/titles/
/api/v1/categories/
/api/v1/genres/
/api/v1/reviews/
/api/v1/comments/
/api/v1/auth/jwt/create/
/api/v1/auth/jwt/refresh/
/api/v1/auth/jwt/verify/
```