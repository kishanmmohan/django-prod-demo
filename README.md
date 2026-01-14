# Django Prod Demo

A production-ready Django API demonstration project implementing the **Services and Selectors** architectural pattern.

## Overview

This project serves as a reference implementation for building scalable and maintainable Django applications. It explicitly separation business logic from views and models to improve testability and maintainability.

### Key Features
- **Django 6.0+ & DRF**: Modern stack.
- **Services & Selectors Architecture**: Strict separation of concerns.
- **Type Hinting**: Comprehensive static typing.
- **OpenAPI/Swagger**: Auto-generated API documentation.

## Prerequisites
- Python 3.12+

## Setup


1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd django-prod-demo
   ```

2. **Install Dependencies**
   We use `uv` for dependency management.
   ```bash
   # Install uv if you haven't already
   # curl -LsSf https://astral.sh/uv/install.sh | sh

   uv sync
   ```

3. **Apply Migrations**
   ```bash
   uv run python manage.py migrate
   ```

4. **Create Superuser**
   ```bash
   uv run python manage.py createsuperuser
   ```

5. **Run Server**
   ```bash
   uv run python manage.py runserver
   ```

## Documentation

- **Swagger UI**: `/api/docs/`
- **OpenAPI Schema**: `/api/schema/`

## Running Tests

```bash
uv run python manage.py test
```
