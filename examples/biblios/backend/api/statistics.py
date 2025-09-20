from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import date, timedelta
from decimal import Decimal

from infrastructure.database import BookModel, MemberModel, LoanModel, ReservationModel
from domain.entities import BookStatus, LoanStatus, ReservationStatus
from application.dtos import LibraryStatisticsDto, MemberStatisticsDto
from database import get_session

router = APIRouter()


@router.get("/library", response_model=LibraryStatisticsDto)
async def get_library_statistics(session: AsyncSession = Depends(get_session)):
    """Get overall library statistics"""

    # Total books
    total_books = await session.scalar(
        select(func.count()).select_from(BookModel).where(BookModel.is_deleted == False)
    )

    # Total members
    total_members = await session.scalar(
        select(func.count()).select_from(MemberModel).where(MemberModel.is_deleted == False)
    )

    # Active loans
    active_loans = await session.scalar(
        select(func.count()).select_from(LoanModel).where(LoanModel.status == LoanStatus.ACTIVE)
    )

    # Overdue loans
    overdue_loans = await session.scalar(
        select(func.count()).select_from(LoanModel).where(
            and_(
                LoanModel.status == LoanStatus.ACTIVE,
                LoanModel.due_date < date.today()
            )
        )
    )

    # Pending reservations
    pending_reservations = await session.scalar(
        select(func.count()).select_from(ReservationModel).where(
            ReservationModel.status == ReservationStatus.PENDING
        )
    )

    # Total fines collected
    total_fines = await session.scalar(
        select(func.sum(MemberModel.total_fines)).select_from(MemberModel)
    ) or Decimal("0.00")

    # Outstanding fines
    outstanding_fines = await session.scalar(
        select(func.sum(MemberModel.outstanding_fines)).select_from(MemberModel)
    ) or Decimal("0.00")

    # Books by category
    category_result = await session.execute(
        select(BookModel.category, func.count()).select_from(BookModel)
        .where(BookModel.is_deleted == False)
        .group_by(BookModel.category)
    )
    books_by_category = {row[0]: row[1] for row in category_result if row[0]}

    # Popular books (most loaned in last 30 days)
    popular_books_query = await session.execute(
        select(
            BookModel.title,
            BookModel.author,
            func.count(LoanModel.id).label('loan_count')
        )
        .select_from(LoanModel)
        .join(BookModel, LoanModel.book_id == BookModel.id)
        .where(LoanModel.loan_date >= date.today() - timedelta(days=30))
        .group_by(BookModel.id, BookModel.title, BookModel.author)
        .order_by(func.count(LoanModel.id).desc())
        .limit(5)
    )
    popular_books = [
        {"title": row[0], "author": row[1], "loan_count": row[2]}
        for row in popular_books_query
    ]

    # Top borrowers
    top_borrowers_query = await session.execute(
        select(
            MemberModel.first_name,
            MemberModel.last_name,
            MemberModel.email,
            func.count(LoanModel.id).label('loan_count')
        )
        .select_from(LoanModel)
        .join(MemberModel, LoanModel.member_id == MemberModel.id)
        .where(LoanModel.loan_date >= date.today() - timedelta(days=30))
        .group_by(MemberModel.id, MemberModel.first_name, MemberModel.last_name, MemberModel.email)
        .order_by(func.count(LoanModel.id).desc())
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
    member = await session.get(MemberModel, member_id)
    if not member:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Member not found")

    # Total books borrowed (all time)
    total_books_borrowed = await session.scalar(
        select(func.count()).select_from(LoanModel).where(LoanModel.member_id == member_id)
    ) or 0

    # Current loans
    current_loans = await session.scalar(
        select(func.count()).select_from(LoanModel).where(
            and_(
                LoanModel.member_id == member_id,
                LoanModel.status == LoanStatus.ACTIVE
            )
        )
    ) or 0

    # Overdue loans
    overdue_loans = await session.scalar(
        select(func.count()).select_from(LoanModel).where(
            and_(
                LoanModel.member_id == member_id,
                LoanModel.status == LoanStatus.ACTIVE,
                LoanModel.due_date < date.today()
            )
        )
    ) or 0

    # Reservation count
    reservation_count = await session.scalar(
        select(func.count()).select_from(ReservationModel).where(
            and_(
                ReservationModel.member_id == member_id,
                ReservationModel.status.in_([ReservationStatus.PENDING, ReservationStatus.READY])
            )
        )
    ) or 0

    # Favorite categories (based on borrowing history)
    category_result = await session.execute(
        select(BookModel.category, func.count())
        .select_from(LoanModel)
        .join(BookModel, LoanModel.book_id == BookModel.id)
        .where(LoanModel.member_id == member_id)
        .group_by(BookModel.category)
        .order_by(func.count().desc())
        .limit(5)
    )
    favorite_categories = [row[0] for row in category_result if row[0]]

    # Borrowing history (last 10 loans)
    from application.services import CirculationService

    loans_query = await session.execute(
        select(LoanModel)
        .where(LoanModel.member_id == member_id)
        .order_by(LoanModel.loan_date.desc())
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
        select(func.count()).select_from(LoanModel).where(
            LoanModel.loan_date == today
        )
    ) or 0

    # Books returned today
    books_returned_today = await session.scalar(
        select(func.count()).select_from(LoanModel).where(
            LoanModel.return_date == today
        )
    ) or 0

    # New members today
    new_members_today = await session.scalar(
        select(func.count()).select_from(MemberModel).where(
            func.date(MemberModel.creation_time) == today
        )
    ) or 0

    # Books due today
    books_due_today = await session.scalar(
        select(func.count()).select_from(LoanModel).where(
            and_(
                LoanModel.status == LoanStatus.ACTIVE,
                LoanModel.due_date == today
            )
        )
    ) or 0

    # Weekly trend (last 7 days)
    weekly_loans = []
    for i in range(7):
        day = today - timedelta(days=i)
        count = await session.scalar(
            select(func.count()).select_from(LoanModel).where(
                LoanModel.loan_date == day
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