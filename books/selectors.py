from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from .models import Book, Category

def category_list() -> QuerySet[Category]:
    return Category.objects.all()

def category_get_by_id(*, category_id: int) -> Category | None:
    return Category.objects.filter(id=category_id).first()

def book_list(*, category_name: str | None = None) -> QuerySet[Book]:
    qs = Book.objects.select_related('category').all()
    if category_name:
        qs = qs.filter(category__name=category_name)
    return qs

def book_get_by_id(*, book_id: int) -> Book:
    return get_object_or_404(Book.objects.select_related('category'), id=book_id)

def book_get_by_isbn(*, isbn: str) -> Book | None:
    return Book.objects.filter(isbn=isbn).first()
