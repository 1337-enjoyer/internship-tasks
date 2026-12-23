import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from categories.models import Category, SubCategory

from .models import Product


def make_image(name='image.jpg'):
    return SimpleUploadedFile(name, b'image-bytes', content_type='image/jpeg')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProductAPITestCase(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Фрукты',
            slug='fruits',
            image=make_image('category.jpg'),
        )
        self.subcategory = SubCategory.objects.create(
            name='Яблоки',
            slug='apples',
            image=make_image('subcategory.jpg'),
            category=self.category,
        )
        self.product = Product.objects.create(
            name='Яблоко Голден',
            slug='apple-golden',
            subcategory=self.subcategory,
            price='89.90',
            image_small=make_image('small.jpg'),
            image_medium=make_image('medium.jpg'),
            image_large=make_image('large.jpg'),
        )

    def test_list_products(self):
        response = self.client.get('/api/v1/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        product = response.data['results'][0]
        self.assertEqual(product['name'], 'Яблоко Голден')
        self.assertEqual(product['slug'], 'apple-golden')
        self.assertEqual(product['category'], 'Фрукты')
        self.assertEqual(product['subcategory'], 'Яблоки')
        self.assertEqual(len(product['images']), 3)

    def test_list_products_is_paginated(self):
        response = self.client.get('/api/v1/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for key in ('count', 'next', 'previous', 'results'):
            self.assertIn(key, response.data)

    def test_list_products_available_for_anonymous(self):
        response = self.client.get('/api/v1/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
