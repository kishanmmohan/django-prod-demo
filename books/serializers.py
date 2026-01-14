from rest_framework import serializers
from .models import Category

class CategoryResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()

class CategoryRequestSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)

class BookResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    author = serializers.CharField()
    isbn = serializers.CharField()
    published_date = serializers.DateField()
    description = serializers.CharField()
    category = CategoryResponseSerializer(allow_null=True)

class BookRequestSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    author = serializers.CharField(max_length=255)
    isbn = serializers.CharField(max_length=13)
    published_date = serializers.DateField()
    description = serializers.CharField(required=False, allow_blank=True)
    category_id = serializers.IntegerField(required=False, allow_null=True)

class PaginatedBookResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.CharField(allow_null=True)
    previous = serializers.CharField(allow_null=True)
    results = BookResponseSerializer(many=True)

class PaginatedCategoryResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.CharField(allow_null=True)
    previous = serializers.CharField(allow_null=True)
    results = CategoryResponseSerializer(many=True)
