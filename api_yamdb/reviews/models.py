from django.contrib.auth import get_user_model
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .constants import (
    MINIMAL_RATING,
    MAXIMAL_RATING,
    MODEL_STRING_REPRESENTATION_LENGTH,
    NAME_MAX_LENGTH,
)
from .validators import validate_year

User = get_user_model()


class Category(models.Model):
    """Категория произведения."""

    name = models.CharField('Название', max_length=NAME_MAX_LENGTH)
    slug = models.SlugField(
        'Слаг',
        max_length=50,
        unique=True,
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ('name',)

    def __str__(self):
        return self.name[:MODEL_STRING_REPRESENTATION_LENGTH]


class Genre(models.Model):
    """Жанр произведения."""

    name = models.CharField('Название', max_length=NAME_MAX_LENGTH)
    slug = models.SlugField(
        'Слаг',
        unique=True,
    )

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ('name',)

    def __str__(self):
        return self.name[:MODEL_STRING_REPRESENTATION_LENGTH]


class Title(models.Model):
    """Произведение."""

    name = models.CharField('Название', max_length=NAME_MAX_LENGTH)

    year = models.SmallIntegerField(
        'Год выпуска',
        validators=(validate_year,)
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='titles',
        verbose_name='Категория',
    )

    description = models.TextField(
        'Описание',
        blank=True,
    )

    genre = models.ManyToManyField(
        Genre,
        verbose_name='Жанр',
    )

    class Meta:
        verbose_name = 'Произведение'
        verbose_name_plural = 'Произведения'
        ordering = ('name',)

    def __str__(self):
        return self.name[:MODEL_STRING_REPRESENTATION_LENGTH]


class Review(models.Model):
    """Отзыв на произведение."""

    title = models.ForeignKey(
        Title,
        on_delete=models.CASCADE,
        verbose_name='Произведение',
    )

    text = models.TextField('Текст отзыва')

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор',
    )

    score = models.PositiveSmallIntegerField(
        'Оценка',
        validators=[
            MinValueValidator(MINIMAL_RATING),
            MaxValueValidator(MAXIMAL_RATING),
        ],
    )

    pub_date = models.DateTimeField(
        'Дата публикации',
        auto_now_add=True,
    )

    class Meta:
        ordering = ('-pub_date',)
        default_related_name = 'reviews'

        constraints = [
            models.UniqueConstraint(
                fields=('title', 'author'),
                name='unique_review_for_title_author',
            )
        ]

        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'

    def __str__(self):
        return self.text[:MODEL_STRING_REPRESENTATION_LENGTH]


class Comment(models.Model):
    """Комментарий к отзыву."""

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        verbose_name='Отзыв',
    )

    text = models.TextField('Текст комментария')

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор',
    )

    pub_date = models.DateTimeField(
        'Дата публикации',
        auto_now_add=True,
    )

    class Meta:
        ordering = ('-pub_date',)
        default_related_name = 'comments'

        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'

    def __str__(self):
        return self.text[:MODEL_STRING_REPRESENTATION_LENGTH]
