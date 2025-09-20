from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import date, timedelta
from decimal import Decimal

from domain.entities import Book, Member, Loan, Reservation, BookStatus, LoanStatus, ReservationStatus
from application.dtos import LibraryStatisticsDto, MemberStatisticsDto
from main import get_session

router = APIRouter()


@router.get("/library", response_model=LibraryStatisticsDto)
async def get_library_statistics(session: AsyncSession = Depends(get_session)):
    """Get overall library statistics"""

    # Total books
    total_books = await session.scalar(
        select(func.count()).select_from(Book).where(Book.is_deleted == False)
    )

    # Total members
    total_members = await session.scalar(
        select(func.count()).select_from(Member).where(Member.is_deleted == False)
    )

    # Active loans
    active_loans = await session.scalar(
        select(func.count()).select_from(Loan).where(Loan.status == LoanStatus.ACTIVE)
    )

    # Overdue loans
    overdue_loans = await session.scalar(
        select(func.count()).select_from(Loan).where(
            and_(
                Loan.status == LoanStatus.ACTIVE,
                Loan.due_date < date.today()
            )
        )
    )

    # Pending reservations
    pending_reservations = await session.scalar(
        select(func.count()).select_from(Reservation).where(
            Reservation.status == ReservationStatus.PENDING
        )
    )

    # Total fines collected
    total_fines = await session.scalar(
        select(func.sum(Member.total_fines)).select_from(Member)
    ) or Decimal("0.00")

    # Outstanding fines
    outstanding_fines = await session.scalar(
        select(func.sum(Member.outstanding_fines)).select_from(Member)
    ) or Decimal("0.00")

    # Books by category
    category_result = await session.execute(
        select(Book.category, func.count()).select_from(Book)
        .where(Book.is_deleted == False)
        .group_by(Book.category)
    )
    books_by_category = {row[0]: row[1] for row in category_result if row[0]}

    # Popular books (most loaned in last 30 days)
    popular_books_query = await session.execute(
        select(
            Book.title,
            Book.author,
            func.count(Loan.id).label('loan_count')
        )
        .select_from(Loan)
        .join(Book, Loan.book_id == Book.id)
        .where(Loan.loan_date >= date.today() - timedelta(days=30))
        .group_by(Book.id, Book.title, Book.author)
        .order_by(func.count(Loan.id).desc())
        .limit(5)
    )
    popular_books = [
        {"title": row[0], "author": row[1], "loan_count": row[2]}
        for row in popular_books_query
    ]

    # Top borrowers
    top_borrowers_query = await session.execute(
        select(
            Member.first_name,
            Member.last_name,
            Member.email,
            func.count(Loan.id).label('loan_count')
        )
        .select_from(Loan)
        .join(Member, Loan.member_id == Member.id)
        .where(Loan.loan_date >= date.today() - timedelta(days=30))
        .group_by(Member.id, Member.first_name, Member.last_name, Member.email)
        .order_by(func.count(Loan.id).desc())
        .limit(5)
    )
    top_borrowers = [
        {
            "name": f"{row[0]} {row[1]}",
            "email": row[2],
            "loan_count": row[3]
        }
        for row in top_borrowers_query
    ]

    return LibraryStatisticsDto(
        total_books=total_books or 0,
        total_members=total_members or 0,
        active_loans=active_loans or 0,
        overdue_loans=overdue_loans or 0,
        pending_reservations=pending_reservations or 0,
        total_fines_collected=total_fines,
        outstanding_fines=outstanding_fines,
        books_by_category=books_by_category,
        popular_books=popular_books,
        top_borrowers=top_borrowers
    )


@router.get("/member/{member_id}", response_model=MemberStatisticsDto)
async def get_member_statistics(
    member_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get statistics for a specific member"""

    # Get member
    member = await session.get(Member, member_id)
    if not member:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Member not found")

    # Total books borrowed (all time)
    total_books_borrowed = await session.scalar(
        select(func.count()).select_from(Loan).where(Loan.member_id == member_id)
    ) or 0

    # Current loans
    current_loans = await session.scalar(
        select(func.count()).select_from(Loan).where(
            and_(
                Loan.member_id == member_id,
                Loan.status == LoanStatus.ACTIVE
            )
        )
    ) or 0

    # Overdue loans
    overdue_loans = await session.scalar(
        select(func.count()).select_from(Loan).where(
            and_(
                Loan.member_id == member_id,
                Loan.status == LoanStatus.ACTIVE,
                Loan.due_date < date.today()
            )
        )
    ) or 0

    # Reservation count
    reservation_count = await session.scalar(
        select(func.count()).select_from(Reservation).where(
            and_(
                Reservation.member_id == member_id,
                Reservation.status.in_([ReservationStatus.PENDING, ReservationStatus.READY])
            )
        )
    ) or 0

    # Favorite categories (based on borrowing history)
    category_result = await session.execute(
        select(Book.category, func.count())
        .select_from(Loan)
        .join(Book, Loan.book_id == Book.id)
        .where(Loan.member_id == member_id)
        .group_by(Book.category)
        .order_by(func.count().desc())
        .limit(5)
    )
    favorite_categories = [row[0] for row in category_result if row[0]]

    # Borrowing history (last 10 loans)
    from application.services import CirculationService

    loans_query = await session.execute(
        select(Loan)
        .where(Loan.member_id == member_id)
        .order_by(Loan.loan_date.desc())
        .limit(10)
    )
    loans = loans_query.scalars().all()

    service = CirculationService(session)
    borrowing_history = []
    for loan in loans:
        loan_dto = await service._map_to_loan_dto(loan)
        borrowing_history.append(loan_dto)

    return MemberStatisticsDto(
        total_books_borrowed=total_books_borrowed,
        current_loans=current_loans,
        overdue_loans=overdue_loans,
        total_fines=member.total_fines,
        outstanding_fines=member.outstanding_fines,
        reservation_count=reservation_count,
        favorite_categories=favorite_categories,
        borrowing_history=borrowing_history
    )


@router.get("/dashboard")
async def get_dashboard_data(session: AsyncSession = Depends(get_session)):
    """Get dashboard summary data"""

    # Today's statistics
    today = date.today()

    # Books checked out today
    books_out_today = await session.scalar(
        select(func.count()).select_from(Loan).where(
            Loan.loan_date == today
        )
    ) or 0

    # Books returned today
    books_returned_today = await session.scalar(
        select(func.count()).select_from(Loan).where(
            Loan.return_date == today
        )
    ) or 0

    # New members today
    new_members_today = await session.scalar(
        select(func.count()).select_from(Member).where(
            func.date(Member.creation_time) == today
        )
    ) or 0

    # Books due today
    books_due_today = await session.scalar(
        select(func.count()).select_from(Loan).where(
            and_(
                Loan.status == LoanStatus.ACTIVE,
                Loan.due_date == today
            )
        )
    ) or 0

    # Weekly trend (last 7 days)
    weekly_loans = []
    for i in range(7):
        day = today - timedelta(days=i)
        count = await session.scalar(
            select(func.count()).select_from(Loan).where(
                Loan.loan_date == day
            )
        ) or 0
        weekly_loans.append({
            "date": day.isoformat(),
            "loans": count
        })

    return {
        "today": {
            "books_out": books_out_today,
            "books_returned": books_returned_today,
            "new_members": new_members_today,
            "books_due": books_due_today
        },
        "weekly_trend": weekly_loans,
        "quick_stats": await get_library_statistics(session)
    }