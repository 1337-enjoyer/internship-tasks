from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from cart.models import Cart, CartItem
from catalog.models import Product
from categories.models import Category

from .serializers import (
    CartAddSerializer,
    CartItemSerializer,
    CartSerializer,
    CartUpdateSerializer,
    CategorySerializer,
    ProductSerializer,
)


def get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.prefetch_related('subcategories').all()
    serializer_class = CategorySerializer


class ProductListView(generics.ListAPIView):
    queryset = Product.objects.select_related('subcategory__category').all()
    serializer_class = ProductSerializer


class CartDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=CartSerializer)
    def get(self, request):
        cart = get_user_cart(request.user)
        serializer = CartSerializer(cart, context={'request': request})
        return Response(serializer.data)

    @extend_schema(
        responses={204: OpenApiResponse(description='Корзина очищена')},
    )
    def delete(self, request):
        cart = get_user_cart(request.user)
        cart.items.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CartItemAddView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=CartAddSerializer,
        responses={201: CartItemSerializer},
    )
    def post(self, request):
        serializer = CartAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']
        cart = get_user_cart(request.user)
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity},
        )
        if not created:
            item.quantity += quantity
            item.save(update_fields=['quantity'])
        output = CartItemSerializer(item, context={'request': request})
        return Response(output.data, status=status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=CartUpdateSerializer, responses=CartItemSerializer)
    def patch(self, request, product_id):
        cart = get_user_cart(request.user)
        item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
        serializer = CartUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item.quantity = serializer.validated_data['quantity']
        item.save(update_fields=['quantity'])
        output = CartItemSerializer(item, context={'request': request})
        return Response(output.data)

    @extend_schema(request=CartUpdateSerializer, responses=CartItemSerializer)
    def put(self, request, product_id):
        return self.patch(request, product_id)

    @extend_schema(
        responses={204: OpenApiResponse(description='Позиция удалена')},
    )
    def delete(self, request, product_id):
        cart = get_user_cart(request.user)
        item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
