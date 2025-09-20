from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from application.services import BookService
from application.dtos import (
    BookDto, CreateBookDto, UpdateBookDto, BookSearchDto
)
from application.services import PagedResultDto

from database import get_session

router = APIRouter()


@router.post("/", response_model=BookDto, status_code=status.HTTP_201_CREATED)
async def create_book(
    dto: CreateBookDto,
    session: AsyncSession = Depends(get_session)
):
    """Create a new book"""
    service = BookService(session)
    try:
        return await service.create_book(dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{book_id}", response_model=BookDto)
async def update_book(
    book_id: str,
    dto: UpdateBookDto,
    session: AsyncSession = Depends(get_session)
):
    """Update book information"""
    service = BookService(session)
    try:
        return await service.update_book(book_id, dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{book_id}", response_model=BookDto)
async def get_book(
    book_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get book by ID"""
    service = BookService(session)
    try:
        return await service.get_book(book_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/", response_model=PagedResultDto[BookDto])
async def get_books(
    page: int = 1,
    page_size: int = 10,
    session: AsyncSession = Depends(get_session)
):
    """Get all books with pagination"""
    service = BookService(session)
    search_dto = BookSearchDto(skip_count=(page - 1) * page_size, max_result_count=page_size)
    return await service.search_books(search_dto)


@router.post("/search", response_model=PagedResultDto[BookDto])
async def search_books(
    dto: BookSearchDto,
    session: AsyncSession = Depends(get_session)
):
    """Search books with filters"""
    service = BookService(session)
    return await service.search_books(dto)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Delete a book"""
    service = BookService(session)
    try:
        await service.delete_book(book_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/isbn/{isbn}", response_model=BookDto)
async def get_book_by_isbn(
    isbn: str,
    session: AsyncSession = Depends(get_session)
):
    """Get book by ISBN"""
    service = BookService(session)
    search_dto = BookSearchDto(isbn=isbn, max_result_count=1)
    result = await service.search_books(search_dto)
    if not result.items:
        raise HTTPException(status_code=404, detail="Book not found")
    return result.items[0]


@router.get("/categories/list", response_model=List[str])
async def get_categories(session: AsyncSession = Depends(get_session)):
    """Get all book categories"""
    from sqlalchemy import select, distinct
    from infrastructure.database import BookModel

    result = await session.execute(select(distinct(BookModel.category)))
    categories = result.scalars().all()
    return [cat for cat in categories if cat]