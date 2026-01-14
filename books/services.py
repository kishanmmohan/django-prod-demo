from django.db import transaction
from rest_framework import serializers
from .models import Book, Category
from .selectors import book_get_by_isbn

# --- Category Services ---

@transaction.atomic
def category_create(*, name: str) -> Category:
    # Just create, simplistic name check if needed but generally not strictly unique unless enforced by DB unique=True which we removed implicitly (though user didn't ask to remove unique constraint on name, just slug. Model doesn't have unique on name currently).
    category = Category.objects.create(name=name)
    return category

@transaction.atomic
def category_update(*, category: Category, data: dict) -> Category:
    non_side_effect_fields = ['name']
    
    for field in non_side_effect_fields:
        if field in data:
            setattr(category, field, data[field])
            
    category.save()
    return category

@transaction.atomic
def category_delete(*, category: Category) -> None:
    # Protect is handled by DB definition but good to catch if needed.
    # We used on_delete=PROTECT, so this will raise ProtectedError if books exist.
    # Service could handle it, but standard Django behavior is fine or wraps it.
    # For now, simplistic delete.
    category.delete()

# --- Book Services ---

@transaction.atomic
def book_create(*, title: str, author: str, isbn: str, published_date, description: str = "", category: Category | None = None) -> Book:
    if book_get_by_isbn(isbn=isbn) is not None:
        raise serializers.ValidationError({"isbn": "A book with this ISBN already exists."})

    book = Book.objects.create(
        title=title,
        author=author,
        isbn=isbn,
        published_date=published_date,
        description=description,
        category=category,
    )
    return book

@transaction.atomic
def book_update(*, book: Book, data: dict) -> Book:
    non_side_effect_fields = ['title', 'author', 'published_date', 'description', 'category']
    
    for field in non_side_effect_fields:
        if field in data:
            setattr(book, field, data[field])
            
    if 'isbn' in data and data['isbn'] != book.isbn:
        if book_get_by_isbn(isbn=data['isbn']) is not None:
             raise serializers.ValidationError({"isbn": "A book with this ISBN already exists."})
        book.isbn = data['isbn']

    book.save()
    return book

@transaction.atomic
def book_delete(*, book: Book) -> None:
    book.delete()
