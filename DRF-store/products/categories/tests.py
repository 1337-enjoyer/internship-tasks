import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category, SubCategory


def make_image(name='image.jpg'):
    return SimpleUploadedFile(name, b'image-bytes', content_type='image/jpeg')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class CategoryAPITestCase(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Фрукты',
            slug='fruits',
            image=make_image('category.jpg'),
        )
        SubCategory.objects.create(
            name='Яблоки',
            slug='apples',
            image=make_image('subcategory.jpg'),
            category=self.category,
        )

    def test_list_categories(self):
        response = self.client.get('/api/v1/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(len(response.data['results']), 1)
        category = response.data['results'][0]
        self.assertEqual(category['name'], 'Фрукты')
        self.assertEqual(category['slug'], 'fruits')
        self.assertEqual(len(category['subcategories']), 1)
        self.assertEqual(category['subcategories'][0]['slug'], 'apples')

    def test_list_categories_is_paginated(self):
        response = self.client.get('/api/v1/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for key in ('count', 'next', 'previous', 'results'):
            self.assertIn(key, response.data)

    def test_list_categories_available_for_anonymous(self):
        response = self.client.get('/api/v1/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
