from django.db import models

from catalog.constants import (
    NAME_MAX_LENGTH,
    PRICE_DECIMAL_PLACES,
    PRICE_MAX_DIGITS,
    SLUG_MAX_LENGTH,
)
from categories.models import SubCategory


class Product(models.Model):
    name = models.CharField('наименование', max_length=NAME_MAX_LENGTH)
    slug = models.SlugField('slug', max_length=SLUG_MAX_LENGTH, unique=True)
    subcategory = models.ForeignKey(
        SubCategory,
        verbose_name='подкатегория',
        related_name='products',
        on_delete=models.CASCADE,
    )
    price = models.DecimalField(
        'цена',
        max_digits=PRICE_MAX_DIGITS,
        decimal_places=PRICE_DECIMAL_PLACES,
    )
    image_small = models.ImageField(
        'изображение (маленькое)', upload_to='products/small/')
    image_medium = models.ImageField(
        'изображение (среднее)', upload_to='products/medium/')
    image_large = models.ImageField(
        'изображение (большое)', upload_to='products/large/')

    class Meta:
        verbose_name = 'продукт'
        verbose_name_plural = 'продукты'
        ordering = ('name',)

    def __str__(self):
        return self.name

    @property
    def category(self):
        return self.subcategory.category
