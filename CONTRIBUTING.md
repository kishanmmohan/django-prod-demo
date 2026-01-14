# Contributing Guide

Welcome to the team! This document outlines the architectural patterns and standards we follow to ensure our codebase remains clean, testable, and maintainable.

## Architectural Pattern: Services and Selectors

We do **not** put business logic in Views or Models. Instead, we use a strict **Services and Selectors** pattern.

### 1. Selectors (`selectors.py`)
**Purpose**: Reading data.

- **Responsibility**: strictly for fetching data from the database.
- **Return Types**: QuerySets, Lists, Dictionaries, or simple Domain Objects.
- **Rules**:
  - NEVER perform write operations (create, update, delete).
  - Use type hinting for all arguments and return values.
  - Can be called by Views or Services.

**Example**:
```python
def book_list(*, category_name: str | None = None) -> QuerySet[Book]:
    """
    Returns a QuerySet of Books, optionally filtered by category name.
    """
    qs = Book.objects.all()
    if category_name:
        qs = qs.filter(category__name=category_name)
    return qs
```

### 2. Services (`services.py`)
**Purpose**: Writing data and Business Logic.

- **Responsibility**: strictly for creating, updating, or deleting data.
- **Rules**:
  - Always use `@transaction.atomic` for operations that involve multiple DB writes.
  - Accept domain-specific arguments (not just `request` or raw `POST` data).
  - Return the primary specific object created/modified, or `None`.
  - Handle validation logic that spans multiple models.

**Example**:
```python
@transaction.atomic
def book_create(*, title: str, isbn: str, ...) -> Book:
    # Business logic validation before writes
    if book_get_by_isbn(isbn=isbn) is not None:
         raise ValidationError("Duplicate ISBN")
    
    # Perform the write
    book = Book.objects.create(title=title, isbn=isbn, ...)
    return book
```

### 3. Views (`views.py` / `api.py`)
**Purpose**: The HTTP Interface.

- **Responsibility**: Formatting requests and responses.
- **Rules**:
  - Keep them THIN.
  - **GET requests**: Call a **Selector**. Serialize the result. Return Response.
  - **POST/PUT/DELETE requests**: Validate input (Standard Serializers). Call a **Service**. Serialize result. Return Response.
  - Do NOT write business logic in views.

**Example (List API with Pagination)**:
```python
class BookListApi(APIView):
    class Pagination(LimitOffsetPagination):
        default_limit = 10
    pagination_class = Pagination

    @extend_schema(responses=PaginatedBookResponseSerializer)
    def get(self, request):
        # 1. Call Selector
        books = selectors.book_list()
        
        # 2. Paginate & Serialize (using global helper if available)
        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=BookResponseSerializer,
            paginated_serializer_class=PaginatedBookResponseSerializer,
            queryset=books,
            request=request,
            view=self
        )
```

**Example (Create API)**:
```python
class BookCreateApi(APIView):
    @extend_schema(request=BookRequestSerializer, responses=BookResponseSerializer)
    def post(self, request):
        # 1. Validate Input
        serializer = BookRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # 2. Call Service
        book = services.book_create(**serializer.validated_data)
        
        # 3. Return Response
        return Response(BookResponseSerializer(book).data, status=status.HTTP_201_CREATED)
```

### 4. Models (`models.py`)
**Purpose**: Database Schema.

- **Responsibility**: Defining the data structure.
- **Rules**:
  - Keep methods minimal (e.g., `__str__`).
  - Avoid complex `save()` overrides; put that logic in a Service.

**Example**:
```python
class Book(models.Model):
    title = models.CharField(max_length=255)
    isbn = models.CharField(max_length=13, unique=True)
    published_date = models.DateField()
    
    # Minimal logic
    def __str__(self):
        return self.title
```

## Development Standards

### Type Hinting
All function signatures must be type-hinted.
```python
def calculate_total(price: Decimal, quantity: int) -> Decimal:
    ...
```

### Testing
- Write tests for every Service and Selector.
- Write strict API tests in `tests.py` verifying success and error cases.

### Formatting
- Follow PEP 8.
