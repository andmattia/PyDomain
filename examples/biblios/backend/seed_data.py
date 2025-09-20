import asyncio
from datetime import date, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

from infrastructure.database import Base, BookModel, MemberModel
from domain.entities import BookStatus, MemberStatus

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost/biblios")


async def seed_database():
    """Seed the database with initial data"""

    engine = create_async_engine(DATABASE_URL, echo=True)

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Seed books
        books_data = [
            {
                "isbn": "9780143127796",
                "title": "To Kill a Mockingbird",
                "author": "Harper Lee",
                "publisher": "Penguin Books",
                "publication_year": 2015,
                "category": "Fiction",
                "total_copies": 3,
                "available_copies": 3,
                "location": "A-101",
                "language": "English",
                "pages": 324,
                "description": "A classic of modern American literature"
            },
            {
                "isbn": "9780451524935",
                "title": "1984",
                "author": "George Orwell",
                "publisher": "Signet Classic",
                "publication_year": 1961,
                "category": "Fiction",
                "total_copies": 2,
                "available_copies": 2,
                "location": "A-102",
                "language": "English",
                "pages": 328,
                "description": "A dystopian social science fiction novel"
            },
            {
                "isbn": "9780747532743",
                "title": "Harry Potter and the Philosopher's Stone",
                "author": "J.K. Rowling",
                "publisher": "Bloomsbury",
                "publication_year": 1997,
                "category": "Fiction",
                "total_copies": 5,
                "available_copies": 5,
                "location": "B-201",
                "language": "English",
                "pages": 223,
                "description": "The first novel in the Harry Potter series"
            },
            {
                "isbn": "9780262033848",
                "title": "Introduction to Algorithms",
                "author": "Thomas H. Cormen",
                "publisher": "MIT Press",
                "publication_year": 2009,
                "category": "Technology",
                "total_copies": 2,
                "available_copies": 2,
                "location": "T-301",
                "language": "English",
                "pages": 1292,
                "description": "Comprehensive textbook on algorithms"
            },
            {
                "isbn": "9780134685991",
                "title": "Effective Java",
                "author": "Joshua Bloch",
                "publisher": "Addison-Wesley",
                "publication_year": 2018,
                "category": "Technology",
                "total_copies": 2,
                "available_copies": 2,
                "location": "T-302",
                "language": "English",
                "pages": 412,
                "edition": "3rd",
                "description": "Best practices for the Java platform"
            },
            {
                "isbn": "9780393347098",
                "title": "Sapiens: A Brief History of Humankind",
                "author": "Yuval Noah Harari",
                "publisher": "Harper",
                "publication_year": 2015,
                "category": "History",
                "total_copies": 3,
                "available_copies": 3,
                "location": "H-401",
                "language": "English",
                "pages": 443,
                "description": "A narrative history of humanity"
            },
            {
                "isbn": "9780465050659",
                "title": "The Design of Everyday Things",
                "author": "Don Norman",
                "publisher": "Basic Books",
                "publication_year": 2013,
                "category": "Non-Fiction",
                "total_copies": 2,
                "available_copies": 2,
                "location": "N-501",
                "language": "English",
                "pages": 368,
                "edition": "Revised",
                "description": "Design principles and user experience"
            },
            {
                "isbn": "9780804139298",
                "title": "Zero to One",
                "author": "Peter Thiel",
                "publisher": "Crown Business",
                "publication_year": 2014,
                "category": "Non-Fiction",
                "total_copies": 2,
                "available_copies": 2,
                "location": "N-502",
                "language": "English",
                "pages": 195,
                "description": "Notes on startups and innovation"
            },
            {
                "isbn": "9781491950357",
                "title": "Building Microservices",
                "author": "Sam Newman",
                "publisher": "O'Reilly Media",
                "publication_year": 2015,
                "category": "Technology",
                "total_copies": 2,
                "available_copies": 2,
                "location": "T-303",
                "language": "English",
                "pages": 280,
                "edition": "1st",
                "description": "Designing fine-grained systems"
            },
            {
                "isbn": "9780141182605",
                "title": "The Great Gatsby",
                "author": "F. Scott Fitzgerald",
                "publisher": "Penguin Classics",
                "publication_year": 2000,
                "category": "Fiction",
                "total_copies": 4,
                "available_copies": 4,
                "location": "A-103",
                "language": "English",
                "pages": 180,
                "description": "A classic American novel"
            }
        ]

        for book_data in books_data:
            book = BookModel(**book_data, status=BookStatus.AVAILABLE)
            session.add(book)

        # Seed members
        members_data = [
            {
                "email": "john.doe@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "phone": "+1234567890",
                "membership_number": "MEM202401001",
                "membership_date": date.today() - timedelta(days=365),
                "expiry_date": date.today() + timedelta(days=365),
                "status": MemberStatus.ACTIVE,
                "address": "123 Main St",
                "city": "New York",
                "postal_code": "10001",
                "country": "USA",
                "date_of_birth": date(1990, 1, 15)
            },
            {
                "email": "jane.smith@example.com",
                "first_name": "Jane",
                "last_name": "Smith",
                "phone": "+1234567891",
                "membership_number": "MEM202401002",
                "membership_date": date.today() - timedelta(days=180),
                "expiry_date": date.today() + timedelta(days=545),
                "status": MemberStatus.ACTIVE,
                "address": "456 Oak Ave",
                "city": "Los Angeles",
                "postal_code": "90001",
                "country": "USA",
                "date_of_birth": date(1985, 6, 20)
            },
            {
                "email": "bob.wilson@example.com",
                "first_name": "Bob",
                "last_name": "Wilson",
                "phone": "+1234567892",
                "membership_number": "MEM202401003",
                "membership_date": date.today() - timedelta(days=90),
                "expiry_date": date.today() + timedelta(days=635),
                "status": MemberStatus.ACTIVE,
                "address": "789 Pine Rd",
                "city": "Chicago",
                "postal_code": "60601",
                "country": "USA",
                "date_of_birth": date(1995, 3, 10)
            },
            {
                "email": "alice.brown@example.com",
                "first_name": "Alice",
                "last_name": "Brown",
                "phone": "+1234567893",
                "membership_number": "MEM202401004",
                "membership_date": date.today() - timedelta(days=30),
                "expiry_date": date.today() + timedelta(days=695),
                "status": MemberStatus.ACTIVE,
                "address": "321 Elm St",
                "city": "Houston",
                "postal_code": "77001",
                "country": "USA",
                "date_of_birth": date(1992, 11, 25)
            },
            {
                "email": "admin@biblios.com",
                "first_name": "Admin",
                "last_name": "User",
                "phone": "+1234567899",
                "membership_number": "MEM202400001",
                "membership_date": date.today() - timedelta(days=730),
                "expiry_date": date.today() + timedelta(days=3650),
                "status": MemberStatus.ACTIVE,
                "address": "1 Library Plaza",
                "city": "New York",
                "postal_code": "10001",
                "country": "USA",
                "max_books_allowed": 10
            }
        ]

        for member_data in members_data:
            member = MemberModel(**member_data)
            session.add(member)

        await session.commit()

        print("✅ Database seeded successfully!")
        print("\nSample Members:")
        print("- john.doe@example.com")
        print("- jane.smith@example.com")
        print("- admin@biblios.com (Librarian)")
        print("\n10 books have been added to the catalog.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())