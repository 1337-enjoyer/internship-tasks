from django.db import models

from categories.constants import NAME_MAX_LENGTH, SLUG_MAX_LENGTH


class Category(models.Model):
    name = models.CharField(
        'наименование', max_length=NAME_MAX_LENGTH, unique=True)
    slug = models.SlugField('slug', max_length=SLUG_MAX_LENGTH, unique=True)
    image = models.ImageField('изображение', upload_to='categories/')

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'категории'
        ordering = ('name',)

    def __str__(self):
        return self.name


class SubCategory(models.Model):
    name = models.CharField(
        'наименование', max_length=NAME_MAX_LENGTH, unique=True)
    slug = models.SlugField('slug', max_length=SLUG_MAX_LENGTH, unique=True)
    image = models.ImageField('изображение', upload_to='subcategories/')
    category = models.ForeignKey(
        Category,
        verbose_name='категория',
        related_name='subcategories',
        on_delete=models.CASCADE,
    )

    class Meta:
        verbose_name = 'подкатегория'
        verbose_name_plural = 'подкатегории'
        ordering = ('name',)

    def __str__(self):
        return self.name
