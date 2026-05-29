import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from reviews.models import (
    Title, Category, Genre, User, Review, Comment
)


class Command(BaseCommand):
    help = 'Загружает данные из CSV-файлов в БД'

    def handle(self, *args, **options):
        data_dir = Path(settings.BASE_DIR) / 'static' / 'data'
        self.stdout.write(f'Путь к данным: {data_dir}')

        config = [
            ('users.csv', User, lambda row: {
                'id': int(row['id']),
                'username': row['username'],
                'email': row['email'],
                'first_name': row.get('first_name', ''),
                'last_name': row.get('last_name', ''),
                'is_staff': row['role'] == 'admin',
                'is_superuser': row['role'] == 'admin',
            }),
            ('category.csv', Category, lambda row: {
                'id': int(row['id']),
                'name': row['name'],
                'slug': row['slug'],
            }),
            ('genre.csv', Genre, lambda row: {
                'id': int(row['id']),
                'name': row['name'],
                'slug': row['slug'],
            }),
            ('titles.csv', Title, lambda row: {
                'id': int(row['id']),
                'name': row['name'],
                'year': int(row['year']),
                'category_id': int(row['category']),
            }),
        ]

        for file_name, model, mapper in config:
            file_path = data_dir / file_name
            if not file_path.exists():
                self.stdout.write(
                    self.style.ERROR(f'Файл не найден: {file_path}'))
                continue

            created_count = 0
            with open(file_path, encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        model.objects.get_or_create(**mapper(row))
                        created_count += 1
                    except Exception as error:
                        self.stdout.write(
                            self.style.WARNING(
                                f'Ошибка в строке {row}: {error}')
                        )

            self.stdout.write(self.style.SUCCESS(
                f'{model.__name__}: загружено {created_count} записей'
            ))

        genre_title_path = data_dir / 'genre_title.csv'
        if genre_title_path.exists():
            with open(genre_title_path, encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        title = Title.objects.get(id=row['title_id'])
                        genre = Genre.objects.get(id=row['genre_id'])
                        title.genre.add(genre)
                    except Exception as error:
                        self.stdout.write(self.style.WARNING(
                            f'Ошибка связи: {error}'))
            self.stdout.write(self.style.SUCCESS(
                'Связи жанров и произведений установлены'))

        relations = [
            ('review.csv', Review, Title, 'title', User, 'author'),
            ('comments.csv', Comment, Review, 'review', User, 'author'),
        ]

        for (
            file_name, model, left, left_field, right, right_field
        ) in relations:
            file_path = data_dir / file_name
            if not file_path.exists():
                self.stdout.write(self.style.ERROR(
                    f'Файл не найден: {file_path}'))
                continue

            created_count = 0
            with open(file_path, encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        left_id_name = f'{left_field}_id'
                        right_id_name = f'{right_field}_id'

                        left_obj = left.objects.get(id=row[left_id_name])

                        if right_field == 'author':
                            right_obj = right.objects.get(id=row['author'])
                        else:
                            right_obj = right.objects.get(id=row[right_id_name])

                        exclude_fields = {
                            left_id_name,
                            right_id_name,
                            right_field,
                        }
                        additional_data = {
                            k: v for k, v in row.
                            items() if k not in exclude_fields
                        }

                        if model is Review:
                            additional_data['score'] = int(
                                additional_data['score'])

                        creation_data = {
                            'id': int(row['id']),
                            left_field: left_obj,
                            right_field: right_obj,
                            **additional_data,
                        }

                        _, created = model.objects.get_or_create(
                            **creation_data)
                        if created:
                            created_count += 1
                    except Exception as error:
                        self.stdout.write(
                            self.style.WARNING(
                                f'Ошибка в строке {row}: {error}')
                        )

            self.stdout.write(self.style.SUCCESS(
                f'{model.__name__}: загружено {created_count} записей'
            ))

        self.stdout.write(self.style.SUCCESS('Все данные успешно загружены'))
