import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from reviews.models import Category, Comment, Genre, Review, Title, User


class Command(BaseCommand):
    help = 'Загружает данные из CSV-файлов в БД'

    def handle(self, *args, **options):
        data_dir = Path(settings.BASE_DIR) / 'static' / 'data'
        self.stdout.write(f'🔍 Путь к данным: {data_dir}')

        simple_models = [
            ('users.csv', User, self.map_user),
            ('category.csv', Category, self.map_category),
            ('genre.csv', Genre, self.map_genre),
            ('titles.csv', Title, self.map_title),
        ]

        for file_name, model, mapper in simple_models:
            self.load_model(data_dir / file_name, model, mapper)

        self.link_genres_to_titles(data_dir / 'genre_title.csv')

        relations = [
            ('review.csv', Review, Title, 'title', User, 'author'),
            ('comments.csv', Comment, Review, 'review', User, 'author'),
        ]

        for (
            file_name,
            model,
            left_model,
            left_field,
            right_model,
            right_field
        ) in relations:
            self.load_relation(
                data_dir / file_name,
                model,
                left_model, left_field,
                right_model, right_field
            )

        self.stdout.write(self.style.SUCCESS('Все данные успешно загружены'))

    def load_model(self, file_path, model, mapper):
        """Универсальная загрузка модели из CSV."""
        if not file_path.exists():
            self.stdout.write(self.style.ERROR(
                f'Файл не найден: {file_path}'))
            return

        created_count = 0
        with open(file_path, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    obj_data = mapper(row)
                    model.objects.get_or_create(**obj_data)
                    created_count += 1
                except Exception as e:
                    self.stdout.write(self.style.WARNING(
                        f'⚠️ Ошибка в строке {row.get("id")}: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'{model.__name__}: загружено {created_count} записей'))

    def link_genres_to_titles(self, file_path):
        """Связывает жанры и произведения через genre_title.csv."""
        if not file_path.exists():
            self.stdout.write(self.style.ERROR(
                f'Файл не найден: {file_path}'))
            return

        linked_count = 0
        with open(file_path, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    title = Title.objects.get(id=row['title_id'])
                    genre = Genre.objects.get(id=row['genre_id'])
                    title.genre.add(genre)
                    linked_count += 1
                except Exception as e:
                    self.stdout.write(self.style.WARNING(
                        f' Ошибка связи: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'Связи жанров и произведений: {linked_count}'))

    def load_relation(
            self,
            file_path,
            model,
            left_model,
            left_field,
            right_model,
            right_field):
        """Универсальная загрузка связанных объектов (Review, Comment)."""
        if not file_path.exists():
            self.stdout.write(self.style.ERROR(
                f'Файл не найден: {file_path}'))
            return

        created_count = 0
        with open(file_path, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    left_obj = left_model.objects.get(
                        id=row[f'{left_field}_id'])
                    right_obj = right_model.objects.get(id=row['author'])

                    exclude_keys = {
                        f'{left_field}_id', f'{right_field}_id', 'author'}
                    extra_data = {
                        k: v for k, v in row.items() if k not in exclude_keys}

                    if model is Review:
                        extra_data['score'] = int(extra_data['score'])

                    creation_data = {
                        'id': int(row['id']),
                        left_field: left_obj,
                        right_field: right_obj,
                        **extra_data,
                    }

                    model.objects.get_or_create(**creation_data)
                    created_count += 1
                except Exception as e:
                    self.stdout.write(self.style.WARNING(
                        f'Ошибка в строке {row.get("id")}: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'{model.__name__}: загружено {created_count} записей'))

    # === Mapper-функции ===

    def map_user(self, row):
        role = row['role']
        is_admin = role == 'admin'
        return {
            'id': int(row['id']),
            'username': row['username'],
            'email': row['email'],
            'first_name': row.get('first_name', ''),
            'last_name': row.get('last_name', ''),
            'bio': row.get('bio', ''),
            'role': role,
            'is_staff': is_admin,
            'is_superuser': is_admin,
        }

    def map_category(self, row):
        return {
            'id': int(row['id']),
            'name': row['name'],
            'slug': row['slug'],
        }

    def map_genre(self, row):
        return {
            'id': int(row['id']),
            'name': row['name'],
            'slug': row['slug'],
        }

    def map_title(self, row):
        return {
            'id': int(row['id']),
            'name': row['name'],
            'year': int(row['year']),
            'category_id': int(row['category']),
        }
