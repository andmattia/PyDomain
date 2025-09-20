from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from application.services import CirculationService
from application.dtos import (
    LoanDto, CreateLoanDto, ReturnLoanDto, RenewLoanDto, LoanSearchDto,
    ReservationDto, CreateReservationDto, ReservationSearchDto,
    CheckoutDto, BatchCheckoutDto
)
from application.services import PagedResultDto
from infrastructure.database import BookModel, LoanModel, ReservationModel
from domain.entities import LoanStatus, ReservationStatus

from database import get_session

router = APIRouter()


@router.post("/checkout", response_model=LoanDto, status_code=status.HTTP_201_CREATED)
async def checkout_book(
    dto: CheckoutDto,
    session: AsyncSession = Depends(get_session)
):
    """Check out a book to a member"""
    service = CirculationService(session)
    try:
        return await service.checkout_book(dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/checkout/batch", response_model=List[LoanDto], status_code=status.HTTP_201_CREATED)
async def batch_checkout(
    dto: BatchCheckoutDto,
    session: AsyncSession = Depends(get_session)
):
    """Check out multiple books to a member"""
    service = CirculationService(session)
    try:
        return await service.batch_checkout(dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/loans/{loan_id}/return", response_model=LoanDto)
async def return_book(
    loan_id: str,
    dto: ReturnLoanDto,
    session: AsyncSession = Depends(get_session)
):
    """Return a loaned book"""
    service = CirculationService(session)
    try:
        return await service.return_book(loan_id, dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/loans/{loan_id}/renew", response_model=LoanDto)
async def renew_loan(
    loan_id: str,
    dto: RenewLoanDto,
    session: AsyncSession = Depends(get_session)
):
    """Renew a loan"""
    service = CirculationService(session)
    try:
        return await service.renew_loan(loan_id, dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/loans/{loan_id}", response_model=LoanDto)
async def get_loan(
    loan_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get loan by ID"""
    loan = await session.get(LoanModel, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")

    service = CirculationService(session)
    return await service._map_to_loan_dto(loan)


@router.post("/loans/search", response_model=PagedResultDto[LoanDto])
async def search_loans(
    dto: LoanSearchDto,
    session: AsyncSession = Depends(get_session)
):
    """Search loans with filters"""
    from sqlalchemy import select, func, and_
    from datetime import date

    query = select(LoanModel)

    # Apply filters
    filters = []
    if dto.member_id:
        filters.append(LoanModel.member_id == dto.member_id)
    if dto.book_id:
        filters.append(LoanModel.book_id == dto.book_id)
    if dto.status:
        filters.append(LoanModel.status == dto.status)
    if dto.overdue_only:
        filters.append(and_(
            LoanModel.status == LoanStatus.ACTIVE,
            LoanModel.due_date < date.today()
        ))

    if filters:
        query = query.where(and_(*filters))

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await session.scalar(count_query)

    # Apply sorting and pagination
    query = query.order_by(LoanModel.loan_date.desc())
    query = query.offset(dto.skip).limit(dto.limit)

    result = await session.execute(query)
    loans = result.scalars().all()

    service = CirculationService(session)
    items = [await service._map_to_loan_dto(loan) for loan in loans]

    return PagedResultDto(
        total_count=total or 0,
        items=items,
        skip=dto.skip,
        max_result_count=dto.limit
    )


@router.post("/reservations", response_model=ReservationDto, status_code=status.HTTP_201_CREATED)
async def create_reservation(
    dto: CreateReservationDto,
    session: AsyncSession = Depends(get_session)
):
    """Create a book reservation"""
    service = CirculationService(session)
    try:
        return await service.create_reservation(dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/reservations/{reservation_id}/cancel", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_reservation(
    reservation_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Cancel a reservation"""
    reservation = await session.get(ReservationModel, reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")

    reservation.cancel()
    await session.commit()


@router.post("/reservations/{reservation_id}/fulfill", status_code=status.HTTP_204_NO_CONTENT)
async def fulfill_reservation(
    reservation_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Fulfill a reservation"""
    reservation = await session.get(ReservationModel, reservation_id)
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")

    reservation.fulfill()
    await session.commit()


@router.get("/member/{member_id}/loans", response_model=PagedResultDto[LoanDto])
async def get_member_loans(
    member_id: str,
    active_only: bool = False,
    session: AsyncSession = Depends(get_session)
):
    """Get loans for a specific member"""
    dto = LoanSearchDto(
        member_id=member_id,
        status=LoanStatus.ACTIVE if active_only else None
    )
    return await search_loans(dto, session)


@router.get("/book/{book_id}/availability")
async def check_book_availability(
    book_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Check book availability"""
    from domain.entities import LoanStatus, ReservationStatus
    from infrastructure.database import BookModel, LoanModel, ReservationModel
    from sqlalchemy import select, func, and_

    book = await session.get(BookModel, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Count active loans
    active_loans = await session.scalar(
        select(func.count()).select_from(LoanModel).where(
            and_(LoanModel.book_id == book_id, LoanModel.status == LoanStatus.ACTIVE)
        )
    )

    # Count pending reservations
    pending_reservations = await session.scalar(
        select(func.count()).select_from(ReservationModel).where(
            and_(
                ReservationModel.book_id == book_id,
                ReservationModel.status.in_([ReservationStatus.PENDING, ReservationStatus.READY])
            )
        )
    )

    return {
        "book_id": book_id,
        "total_copies": book.total_copies,
        "available_copies": book.available_copies,
        "active_loans": active_loans,
        "pending_reservations": pending_reservations,
        "is_available": book.available_copies > 0
    }