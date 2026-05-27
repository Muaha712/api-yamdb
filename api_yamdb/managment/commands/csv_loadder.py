import csv
from pathlib import Path

from django.core.management.base import BaseCommand

from api_yamdb.reviews.models import (
    Title, Category, Genre, User, Review, Comment)


class Command(BaseCommand):
    help = "Загружает данные из CSV-файлов в БД"

    def handle(self, *args, **options):
        data_dir = Path(__file__).resolve(
        ).parent.parent.parent / "static" / "data"

        self.stdout.write(f"Путь к данным: {data_dir}")

        config = [
            ("users.csv", User, lambda row: {
                'username': row['username'],
                'email': row['email'],
                'first_name': row.get('first_name', ''),
                'last_name': row.get('last_name', ''),
                'is_staff': row['role'] == 'admin',
                'is_superuser': row['role'] == 'admin'
            }),
            (
                "category.csv", Category, lambda row: {
                    'id': int(row['id']),
                    'name': row['name'],
                    'slug': row['slug']
                }),
            ("genre.csv", Genre, lambda row: {
                'id': int(row['id']),
                'name': row['name'],
                'slug': row['slug']
            }),
            ("titles.csv", Title, lambda row: {
                'id': int(row['id']),
                'name': row['name'],
                'year': int(row['year']),
                'category_id': int(row['category'])
            }),
        ]

        for file_name, model, mapper in config:
            file_path = data_dir / file_name
            if not file_path.exists():
                self.stdout.write(self.style.ERROR(
                    f"Файл не найден: {file_path}"))
                continue

            created_count = 0
            with open(file_path, encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        model.objects.get_or_create(**mapper(row))
                        created_count += 1
                    except Exception as error:
                        self.stdout.write(
                            self.style.WARNING(
                                f"Ошибка в строке {row}: {error}"
                            ))

            self.stdout.write(self.style.SUCCESS(
                f"{model.__name__}: загружено {created_count} записей"))

        file_path = data_dir / "genre_title.csv"
        if file_path.exists():
            with open(file_path, encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        title = Title.objects.get(id=row["title_id"])
                        genre = Genre.objects.get(id=row["genre_id"])
                        title.genre.add(genre)
                    except Exception as error:
                        self.stdout.write(self.style.WARNING(
                            f"Ошибка связи: {error}"))
            self.stdout.write(self.style.SUCCESS(
                "Связи жанров и произведений установлены"))

        for file_name, model, left, right in [
            ("review.csv", Review, Title, User),
            ("comments.csv", Comment, Review, User),
        ]:
            file_path = data_dir / file_name
            if not file_path.exists():
                self.stdout.write(self.style.ERROR(
                    f"Файл не найден: {file_path}"))
                continue

        created_count = 0
        with open(file_path, encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    left_name = left.__name__.lower()
                    right_name = right.__name__.lower()

                    left_obj = left.objects.get(id=row[f"{left_name}_id"])
                    right_obj = right.objects.get(id=row[f"{right_name}_id"])

                    exclude_fields = [
                        f"{left_name}_id", f"{right_name}_id", "id"]
                    additional_data = {
                        k: v for k, v in row.items() if k not in exclude_fields
                    }

                    creation_data = {
                        left_name: left_obj,
                        right_name: right_obj,
                        **additional_data
                    }

                    obj, created = model.objects.get_or_create(**creation_data)
                    if created:
                        created_count += 1
                except Exception as error:
                    self.stdout.write(
                        self.style.WARNING(f"Ошибка в строке: {error}"))

            self.stdout.write(self.style.SUCCESS(
                f"{model.__name__}: загружено {created_count} записей"))

        self.stdout.write(self.style.SUCCESS("Все данные успешно загружены"))
