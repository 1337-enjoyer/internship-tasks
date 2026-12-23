from django.urls import path

from .views import (
    CartDetailView,
    CartItemAddView,
    CartItemDetailView,
    CategoryListView,
    ProductListView,
)

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('products/', ProductListView.as_view(), name='product-list'),
    path('cart/', CartDetailView.as_view(), name='cart-detail'),
    path('cart/items/', CartItemAddView.as_view(), name='cart-item-add'),
    path(
        'cart/items/<int:product_id>/',
        CartItemDetailView.as_view(),
        name='cart-item-detail',
    ),
]
