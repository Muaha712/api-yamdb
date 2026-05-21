from datetime import datetime

from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator

from .constants import MODEL_STRING_REPRESENTATION_LENGTH


class Category(models.Model):
    name = models.CharField('Название', max_length=256)
    slug = models.SlugField(unique=True)

    def __str__(self):
        self.name[:MODEL_STRING_REPRESENTATION_LENGTH]


class Genre(models.Model):
    name = models.CharField('Название', max_length=256)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name[:MODEL_STRING_REPRESENTATION_LENGTH]


class Title(models.Model):
    name = models.CharField('Название', max_length=256)
    year = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1900), MaxValueValidator(datetime.now().year)
        ]
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name='titles')

    def __str__(self):
        return self.name[:MODEL_STRING_REPRESENTATION_LENGTH]
