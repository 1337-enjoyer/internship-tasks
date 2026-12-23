from django.conf import settings
from django.db import models

from cart.constants import CART_ITEM_DEFAULT_QUANTITY
from catalog.models import Product


class Cart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        verbose_name='пользователь',
        related_name='cart',
        on_delete=models.CASCADE,
    )

    class Meta:
        verbose_name = 'корзина'
        verbose_name_plural = 'корзины'

    def __str__(self):
        return f'Корзина {self.user}'


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        verbose_name='корзина',
        related_name='items',
        on_delete=models.CASCADE,
    )
    product = models.ForeignKey(
        Product,
        verbose_name='продукт',
        related_name='cart_items',
        on_delete=models.CASCADE,
    )
    quantity = models.PositiveIntegerField(
        'количество', default=CART_ITEM_DEFAULT_QUANTITY)

    class Meta:
        verbose_name = 'позиция корзины'
        verbose_name_plural = 'позиции корзины'
        constraints = [
            models.UniqueConstraint(
                fields=('cart', 'product'),
                name='unique_cart_product',
            ),
        ]

    def __str__(self):
        return f'{self.product} x {self.quantity}'

    @property
    def total_price(self):
        return self.product.price * self.quantity
