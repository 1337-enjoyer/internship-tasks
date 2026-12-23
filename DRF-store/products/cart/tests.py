import tempfile
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from categories.models import Category, SubCategory
from catalog.models import Product
from .models import CartItem

User = get_user_model()


def make_image(name='image.jpg'):
    return SimpleUploadedFile(name, b'image-bytes', content_type='image/jpeg')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class CartAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='buyer',
            password='pass12345',
        )
        self.token = Token.objects.create(user=self.user)
        category = Category.objects.create(
            name='Фрукты',
            slug='fruits',
            image=make_image('category.jpg'),
        )
        subcategory = SubCategory.objects.create(
            name='Яблоки',
            slug='apples',
            image=make_image('subcategory.jpg'),
            category=category,
        )
        self.product = Product.objects.create(
            name='Яблоко Голден',
            slug='apple-golden',
            subcategory=subcategory,
            price='100.00',
            image_small=make_image('small.jpg'),
            image_medium=make_image('medium.jpg'),
            image_large=make_image('large.jpg'),
        )

    def authenticate(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')

    def test_add_to_cart_requires_authentication(self):
        response = self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 2},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_add_product_to_cart(self):
        self.authenticate()
        response = self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 2},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['quantity'], 2)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_add_same_product_increments_quantity(self):
        self.authenticate()
        self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 1},
            format='json',
        )
        response = self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 2},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['quantity'], 3)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_get_cart_with_totals(self):
        self.authenticate()
        self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 3},
            format='json',
        )
        response = self.client.get('/api/v1/cart/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_quantity'], 3)
        self.assertEqual(response.data['total_price'], Decimal('300.00'))

    def test_update_cart_item_quantity(self):
        self.authenticate()
        self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 1},
            format='json',
        )
        response = self.client.patch(
            f'/api/v1/cart/items/{self.product.id}/',
            {'quantity': 5},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['quantity'], 5)

    def test_delete_cart_item(self):
        self.authenticate()
        self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 1},
            format='json',
        )
        response = self.client.delete(
            f'/api/v1/cart/items/{self.product.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_clear_cart(self):
        self.authenticate()
        self.client.post(
            '/api/v1/cart/items/',
            {'product_id': self.product.id, 'quantity': 4},
            format='json',
        )
        response = self.client.delete('/api/v1/cart/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(CartItem.objects.count(), 0)


class TokenAuthTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='tokenuser',
            password='pass12345',
        )

    def test_obtain_token(self):
        response = self.client.post(
            '/api/token/',
            {'username': 'tokenuser', 'password': 'pass12345'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
