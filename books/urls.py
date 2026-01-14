from django.urls import path
from . import views

urlpatterns = [
    # Books
    path('books/', views.BookListApi.as_view(), name='book-list'),
    path('books/<int:book_id>/', views.BookDetailApi.as_view(), name='book-detail'),
    
    # Categories
    path('categories/', views.CategoryListApi.as_view(), name='category-list'),
    path('categories/<int:category_id>/', views.CategoryDetailApi.as_view(), name='category-detail'),
]
