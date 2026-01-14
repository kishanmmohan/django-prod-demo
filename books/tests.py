from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Book, Category

class CategoryApiTests(APITestCase):
    def setUp(self):
        self.category_data = {
            "name": "Science Fiction"
        }
        self.list_url = reverse('category-list')

    def test_create_category(self):
        response = self.client.post(self.list_url, self.category_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(Category.objects.get().name, "Science Fiction")

    def test_list_categories(self):
        self.client.post(self.list_url, self.category_data, format='json')
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_update_category(self):
        create_resp = self.client.post(self.list_url, self.category_data, format='json')
        category_id = create_resp.data['id']
        detail_url = reverse('category-detail', args=[category_id])

        update_data = self.category_data.copy()
        update_data['name'] = "Sci-Fi"
        
        response = self.client.put(detail_url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], "Sci-Fi")
        self.assertEqual(Category.objects.get(id=category_id).name, "Sci-Fi")

    def test_delete_category(self):
        create_resp = self.client.post(self.list_url, self.category_data, format='json')
        category_id = create_resp.data['id']
        detail_url = reverse('category-detail', args=[category_id])
        
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Category.objects.count(), 0)


class BookApiTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Fiction")
        self.other_category = Category.objects.create(name="Non-Fiction")
        
        self.book_data = {
            "title": "Test Book",
            "author": "Test Author",
            "isbn": "1234567890123",
            "published_date": "2023-01-01",
            "description": "Test Description",
            "category_id": self.category.id
        }
        self.list_url = reverse('book-list')

    def test_create_book(self):
        response = self.client.post(self.list_url, self.book_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Book.objects.count(), 1)
        book = Book.objects.get()
        self.assertEqual(book.title, "Test Book")
        self.assertEqual(book.category, self.category)

    def test_create_duplicate_isbn(self):
        self.client.post(self.list_url, self.book_data, format='json')
        response = self.client.post(self.list_url, self.book_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("isbn", response.data)

    def test_create_book_invalid_category_id(self):
        data = self.book_data.copy()
        data['category_id'] = 999999
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("category_id", response.data)

    def test_list_books(self):
        self.client.post(self.list_url, self.book_data, format='json')
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check pagination metadata
        self.assertIn('count', response.data)
        self.assertIn('next', response.data)
        self.assertIn('previous', response.data)
        self.assertIn('results', response.data)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['category']['id'], self.category.id)

    def test_list_books_filter_by_category(self):
        # Create books in different categories
        self.client.post(self.list_url, self.book_data, format='json')
        
        other_book_data = self.book_data.copy()
        other_book_data['isbn'] = "9876543210987"
        other_book_data['category_id'] = self.other_category.id
        self.client.post(self.list_url, other_book_data, format='json')
        
        # Filter by Fiction
        response = self.client.get(self.list_url, {'category': self.category.name})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['isbn'], "1234567890123")

    def test_get_book_detail(self):
        create_resp = self.client.post(self.list_url, self.book_data, format='json')
        book_id = create_resp.data['id']
        detail_url = reverse('book-detail', args=[book_id])
        
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.book_data['title'])
        self.assertEqual(response.data['category']['id'], self.category.id)

    def test_update_book(self):
        create_resp = self.client.post(self.list_url, self.book_data, format='json')
        book_id = create_resp.data['id']
        detail_url = reverse('book-detail', args=[book_id])
        
        update_data = self.book_data.copy()
        update_data['title'] = "Updated Title"
        # Change category
        update_data['category_id'] = self.other_category.id
        
        response = self.client.put(detail_url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Updated Title")
        
        book = Book.objects.get(id=book_id)
        self.assertEqual(book.title, "Updated Title")
        self.assertEqual(book.category, self.other_category)

    def test_delete_book(self):
        create_resp = self.client.post(self.list_url, self.book_data, format='json')
        book_id = create_resp.data['id']
        detail_url = reverse('book-detail', args=[book_id])
        
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Book.objects.count(), 0)
