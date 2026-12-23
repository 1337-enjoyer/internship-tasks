from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from cart.models import Cart, CartItem
from catalog.models import Product
from categories.models import Category, SubCategory


class SubCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SubCategory
        fields = ('id', 'name', 'slug', 'image')


class CategorySerializer(serializers.ModelSerializer):
    subcategories = SubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'image', 'subcategories')


class ProductSerializer(serializers.ModelSerializer):
    category = serializers.CharField(
        source='subcategory.category.name', read_only=True,
    )
    subcategory = serializers.CharField(
        source='subcategory.name', read_only=True,
    )
    images = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            'id', 'name', 'slug', 'category', 'subcategory', 'price', 'images',
        )

    @extend_schema_field(serializers.ListField(child=serializers.URLField()))
    def get_images(self, obj):
        request = self.context.get('request')
        result = []
        for image in (obj.image_small, obj.image_medium, obj.image_large):
            if not image:
                continue
            url = image.url
            if request is not None:
                url = request.build_absolute_uri(url)
            result.append(url)
        return result


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    total_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True,
    )

    class Meta:
        model = CartItem
        fields = ('id', 'product', 'quantity', 'total_price')


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_quantity = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ('id', 'items', 'total_quantity', 'total_price')

    @extend_schema_field(serializers.IntegerField())
    def get_total_quantity(self, obj):
        return sum(item.quantity for item in obj.items.all())

    @extend_schema_field(
        serializers.DecimalField(max_digits=12, decimal_places=2),
    )
    def get_total_price(self, obj):
        return sum(
            (item.product.price * item.quantity for item in obj.items.all()),
            start=0,
        )


class CartAddSerializer(serializers.Serializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
    )
    quantity = serializers.IntegerField(min_value=1, default=1)


class CartUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)
