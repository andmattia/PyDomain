# Biblios - Library Management System

A complete library management system built with PyDomain Framework, demonstrating domain-driven design principles and full-stack development with Python and React.

## Features

- **Book Management**: Add, edit, delete, and search books
- **Member Management**: Register library members and manage their profiles
- **Loan System**: Check out and return books with due date tracking
- **Fine Calculation**: Automatic late fee calculation
- **Reservation System**: Reserve books that are currently checked out
- **Dashboard**: Statistics and analytics for library operations
- **Multi-language Support**: English and Spanish interfaces
- **Role-Based Access**: Librarian and Member roles with different permissions

## Architecture

The application follows Domain-Driven Design with the following bounded contexts:

- **Catalog**: Book management and categorization
- **Membership**: Member registration and management
- **Circulation**: Loan, return, and reservation handling

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 13+
- Redis (for caching and background jobs)

### Backend Setup

```bash
cd backend
cp .env.example .env
# Edit .env with your database credentials

poetry install
poetry run alembic upgrade head
poetry run python seed_data.py
poetry run uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Default Users

After seeding:
- **Librarian**: admin@biblios.com / Admin123!
- **Member**: john.doe@example.com / Member123!

## API Documentation

Once running, visit http://localhost:8000/docs for Swagger UI documentation.

## Technology Stack

- **Backend**: Python, FastAPI, SQLAlchemy, PostgreSQL
- **Frontend**: React, TypeScript, Ant Design, React Query
- **Framework**: PyDomain (Python port of ABP Framework)