from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import LimitOffsetPagination
from drf_spectacular.utils import extend_schema, OpenApiParameter
from .serializers import (
    BookRequestSerializer, BookResponseSerializer, 
    CategoryRequestSerializer, CategoryResponseSerializer,
    PaginatedBookResponseSerializer, PaginatedCategoryResponseSerializer
)
from . import services, selectors


def get_paginated_response(*, pagination_class, serializer_class, paginated_serializer_class, queryset, request, view):
    paginator = pagination_class()
    paginated_queryset = paginator.paginate_queryset(queryset, request, view=view)
    
    serializer = serializer_class(paginated_queryset, many=True)
    
    paginated_data = {
        'count': paginator.count,
        'next': paginator.get_next_link(),
        'previous': paginator.get_previous_link(),
        'results': serializer.data
    }
    
    return Response(paginated_serializer_class(paginated_data).data)

# --- Category Views ---

class CategoryListApi(APIView):
    class Pagination(LimitOffsetPagination):
        default_limit = 10
    pagination_class = Pagination

    @extend_schema(
        responses=PaginatedCategoryResponseSerializer,
        tags=['Categories']
    )
    def get(self, request):
        categories = selectors.category_list()
        
        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=CategoryResponseSerializer,
            paginated_serializer_class=PaginatedCategoryResponseSerializer,
            queryset=categories,
            request=request,
            view=self
        )

    @extend_schema(
        request=CategoryRequestSerializer,
        responses=CategoryResponseSerializer,
        tags=['Categories']
    )
    def post(self, request):
        serializer = CategoryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        category = services.category_create(**serializer.validated_data)
        
        output_serializer = CategoryResponseSerializer(category)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

class CategoryDetailApi(APIView):
    @extend_schema(
        responses=CategoryResponseSerializer,
        tags=['Categories']
    )
    def get(self, request, category_id):
        category = selectors.category_get_by_id(category_id=category_id)
        if not category:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CategoryResponseSerializer(category)
        return Response(serializer.data)

    @extend_schema(
        request=CategoryRequestSerializer,
        responses=CategoryResponseSerializer,
        tags=['Categories']
    )
    def put(self, request, category_id):
        category = selectors.category_get_by_id(category_id=category_id)
        if not category:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        serializer = CategoryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        category = services.category_update(category=category, data=serializer.validated_data)
        
        output_serializer = CategoryResponseSerializer(category)
        return Response(output_serializer.data)
        
    @extend_schema(
        tags=['Categories'],
        responses={204: None}
    )
    def delete(self, request, category_id):
        category = selectors.category_get_by_id(category_id=category_id)
        if not category:
            return Response(status=status.HTTP_404_NOT_FOUND)

        services.category_delete(category=category)
        return Response(status=status.HTTP_204_NO_CONTENT)

# --- Book Views ---

class BookListApi(APIView):
    class Pagination(LimitOffsetPagination):
        default_limit = 10
    pagination_class = Pagination

    @extend_schema(
        parameters=[
            OpenApiParameter(name='category', description='Filter by category name', required=False, type=str),
        ],
        responses=PaginatedBookResponseSerializer,
        tags=['Books']
    )
    def get(self, request):
        category_name = request.query_params.get('category')
        books = selectors.book_list(category_name=category_name)
        
        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=BookResponseSerializer,
            paginated_serializer_class=PaginatedBookResponseSerializer,
            queryset=books,
            request=request,
            view=self
        )

    @extend_schema(
        request=BookRequestSerializer,
        responses=BookResponseSerializer,
        tags=['Books']
    )
    def post(self, request):
        serializer = BookRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        category_id = data.pop('category_id', None)
        category = None
        if category_id:
            category = selectors.category_get_by_id(category_id=category_id)
            if not category:
                # Decide if we want 400 or just None, usually 400 if ID provided but invalid
                return Response({'category_id': ['Invalid category ID.']}, status=status.HTTP_400_BAD_REQUEST)

        book = services.book_create(**data, category=category)
        
        output_serializer = BookResponseSerializer(book)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

class BookDetailApi(APIView):
    @extend_schema(
        responses=BookResponseSerializer,
        tags=['Books']
    )
    def get(self, request, book_id):
        book = selectors.book_get_by_id(book_id=book_id)
        serializer = BookResponseSerializer(book)
        return Response(serializer.data)

    @extend_schema(
        request=BookRequestSerializer,
        responses=BookResponseSerializer,
        tags=['Books']
    )
    def put(self, request, book_id):
        book = selectors.book_get_by_id(book_id=book_id)
        
        serializer = BookRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        category_id = data.pop('category_id', None)
        
        # If category_id is explicitly passed, verify it
        if category_id is not None:
             category = selectors.category_get_by_id(category_id=category_id)
             if not category:
                 return Response({'category_id': ['Invalid category ID.']}, status=status.HTTP_400_BAD_REQUEST)
             data['category'] = category
        elif 'category_id' in serializer.initial_data: 
             # Key sent but None (if allowed) or logic if we want to support unsetting? 
             # Serializer `allow_null=True` on IntegerField permits None.
             # If passed None, we might want to unset it.
             # data['category'] = None would be the logic if category_id is None.
             if category_id is None:
                 data['category'] = None

        book = services.book_update(book=book, data=data)
        
        output_serializer = BookResponseSerializer(book)
        return Response(output_serializer.data)
        
    @extend_schema(
        tags=['Books'],
        responses={204: None}
    )
    def delete(self, request, book_id):
        book = selectors.book_get_by_id(book_id=book_id)
        services.book_delete(book=book)
        return Response(status=status.HTTP_204_NO_CONTENT)
