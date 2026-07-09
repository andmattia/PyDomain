from typing import List, Optional
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from pydomain.ddd.application import PagedResultDto, ApplicationService
from infrastructure.database import (
    BookModel, MemberModel, LoanModel, ReservationModel
)

class BusinessException(Exception):
    """Base exception for business logic errors."""
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message

from domain.entities import (
    Book, Member, Loan, Reservation,
    BookStatus, MemberStatus, LoanStatus, ReservationStatus
)
from application.dtos import (
    BookDto, CreateBookDto, UpdateBookDto, BookSearchDto,
    MemberDto, CreateMemberDto, UpdateMemberDto, MemberSearchDto,
    LoanDto, CreateLoanDto, ReturnLoanDto, RenewLoanDto, LoanSearchDto,
    ReservationDto, CreateReservationDto, ReservationSearchDto,
    LibraryStatisticsDto, MemberStatisticsDto,
    CheckoutDto, BatchCheckoutDto, PayFineDto
)


class BookService(ApplicationService):
    """Service for managing books"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_book(self, dto: CreateBookDto) -> BookDto:
        """Create a new book"""
        # Check if ISBN already exists
        existing = await self.session.scalar(
            select(BookModel).where(BookModel.isbn == dto.isbn)
        )
        if existing:
            raise BusinessException("DUPLICATE_ISBN", f"Book with ISBN {dto.isbn} already exists")

        db_book = BookModel(
            isbn=dto.isbn,
            title=dto.title,
            author=dto.author,
            publisher=dto.publisher,
            publication_year=dto.publication_year,
            category=dto.category
        )

        # Set optional fields
        if dto.total_copies:
            db_book.total_copies = dto.total_copies
            db_book.available_copies = dto.total_copies
        if dto.location:
            db_book.location = dto.location
        if dto.description:
            db_book.description = dto.description
        if dto.cover_image_url:
            db_book.cover_image_url = dto.cover_image_url
        if dto.language:
            db_book.language = dto.language
        if dto.pages:
            db_book.pages = dto.pages
        if dto.edition:
            db_book.edition = dto.edition

        self.session.add(db_book)
        await self.session.commit()
        await self.session.refresh(db_book)

        return self._map_to_book_dto(db_book)

    async def update_book(self, id: str, dto: UpdateBookDto) -> BookDto:
        """Update an existing book"""
        result = await self.session.execute(
            select(BookModel).where(BookModel.id == id)
        )
        book = result.scalar_one_or_none()
        
        if not book:
            raise BusinessException("BOOK_NOT_FOUND", f"Book with id {id} not found")
        
        # Update fields
        for field, value in dto.dict(exclude_unset=True).items():
            setattr(book, field, value)
        
        await self.session.commit()
        await self.session.refresh(book)
        
        return self._map_to_book_dto(book)

    async def get_book(self, id: str) -> BookDto:
        """Get book by ID"""
        book = await self.session.get(BookModel, id)
        if not book:
            raise BusinessException("BOOK_NOT_FOUND", f"Book with ID {id} not found")
        return self._map_to_book_dto(book)

    async def search_books(self, dto: BookSearchDto) -> PagedResultDto[BookDto]:
        """Search books with filters"""
        query = select(BookModel).where(BookModel.is_deleted == False)

        # Apply filters
        if dto.title:
            query = query.where(BookModel.title.ilike(f"%{dto.title}%"))
        if dto.author:
            query = query.where(BookModel.author.ilike(f"%{dto.author}%"))
        if dto.isbn:
            query = query.where(BookModel.isbn == dto.isbn)
        if dto.category:
            query = query.where(BookModel.category == dto.category)
        if dto.status:
            query = query.where(BookModel.status == dto.status)

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.session.scalar(count_query)

        # Apply sorting
        if dto.sort_by:
            if dto.sort_desc:
                query = query.order_by(getattr(BookModel, dto.sort_by).desc())
            else:
                query = query.order_by(getattr(BookModel, dto.sort_by))
        else:
            query = query.order_by(BookModel.title)

        # Apply pagination
        query = query.offset(dto.skip).limit(dto.limit)

        result = await self.session.execute(query)
        books = result.scalars().all()

        return PagedResultDto(
            items=[self._map_to_book_dto(book) for book in books],
            total_count=total or 0,
            skip=dto.skip,
            max_result_count=dto.limit
        )

    async def delete_book(self, id: str) -> None:
        """Delete book by ID"""
        book = await self.session.get(BookModel, id)
        if not book:
            raise BusinessException("BOOK_NOT_FOUND", f"Book with id {id} not found")
        
        # Soft delete
        book.is_deleted = True
        book.deletion_time = datetime.utcnow()
        
        await self.session.commit()

    def _map_to_book_dto(self, book: BookModel) -> BookDto:
        """Map book model to DTO"""
        # Ensure proper default values for None fields
        cover_image_url = book.cover_image_url if book.cover_image_url is not None else ""
        edition = book.edition if book.edition is not None else "1st"
        creation_time = book.creation_time if book.creation_time is not None else datetime.utcnow()
        
        return BookDto(
            id=book.id,
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            publisher=book.publisher,
            publication_year=book.publication_year,
            category=book.category,
            status=book.status,
            total_copies=book.total_copies,
            available_copies=book.available_copies,
            location=book.location or "",
            description=book.description or "",
            cover_image_url=cover_image_url,
            language=book.language or "English",
            pages=book.pages or 0,
            edition=edition,
            creation_time=creation_time,
            creator_id=book.creator_id,
            last_modification_time=book.last_modification_time,
            last_modifier_id=book.last_modifier_id
        )


class MemberService(ApplicationService):
    """Member management service"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def register_member(self, dto: CreateMemberDto) -> MemberDto:
        """Register a new member"""
        # Check if email already exists
        existing = await self.session.scalar(
            select(MemberModel).where(MemberModel.email == dto.email)
        )
        if existing:
            raise BusinessException("DUPLICATE_EMAIL", f"Member with email {dto.email} already exists")

        member = MemberModel(
            email=dto.email,
            first_name=dto.first_name,
            last_name=dto.last_name,
            phone=dto.phone
        )

        # Set optional fields
        if dto.address:
            member.address = dto.address
        if dto.city:
            member.city = dto.city
        if dto.postal_code:
            member.postal_code = dto.postal_code
        if dto.country:
            member.country = dto.country
        if dto.date_of_birth:
            member.date_of_birth = dto.date_of_birth

        self.session.add(member)
        await self.session.commit()
        await self.session.refresh(member)

        return self._map_to_member_dto(member)

    async def update_member(self, id: str, dto: UpdateMemberDto) -> MemberDto:
        """Update member information"""
        member = await self.session.get(MemberModel, id)
        if not member:
            raise BusinessException("MEMBER_NOT_FOUND", f"Member with ID {id} not found")

        # Update fields if provided
        if dto.email:
            member.email = dto.email
        if dto.first_name:
            member.first_name = dto.first_name
        if dto.last_name:
            member.last_name = dto.last_name
        if dto.phone:
            member.phone = dto.phone
        if dto.address is not None:
            member.address = dto.address
        if dto.city is not None:
            member.city = dto.city
        if dto.postal_code is not None:
            member.postal_code = dto.postal_code
        if dto.country is not None:
            member.country = dto.country
        if dto.date_of_birth is not None:
            member.date_of_birth = dto.date_of_birth

        await self.session.commit()
        await self.session.refresh(member)

        return self._map_to_member_dto(member)

    async def get_member(self, id: str) -> MemberDto:
        """Get member by ID"""
        member = await self.session.get(MemberModel, id)
        if not member:
            raise BusinessException("MEMBER_NOT_FOUND", f"Member with ID {id} not found")
        return self._map_to_member_dto(member)

    async def search_members(self, dto: MemberSearchDto) -> PagedResultDto[MemberDto]:
        """Search members with filters"""
        query = select(MemberModel).where(MemberModel.is_deleted == False)

        # Apply filters
        if dto.name:
            query = query.where(
                or_(
                    MemberModel.first_name.ilike(f"%{dto.name}%"),
                    MemberModel.last_name.ilike(f"%{dto.name}%")
                )
            )
        if dto.email:
            query = query.where(MemberModel.email.ilike(f"%{dto.email}%"))
        if dto.membership_number:
            query = query.where(MemberModel.membership_number == dto.membership_number)
        if dto.status:
            query = query.where(MemberModel.status == dto.status)

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.session.scalar(count_query)

        # Apply sorting
        query = query.order_by(MemberModel.last_name, MemberModel.first_name)

        # Apply pagination
        query = query.offset(dto.skip).limit(dto.limit)

        result = await self.session.execute(query)
        members = result.scalars().all()

        return PagedResultDto(
            total_count=total or 0,
            items=[self._map_to_member_dto(member) for member in members],
            skip=dto.skip,
            max_result_count=dto.limit
        )

    async def suspend_member(self, id: str, reason: str) -> None:
        """Suspend a member"""
        member = await self.session.get(MemberModel, id)
        if not member:
            raise BusinessException("MEMBER_NOT_FOUND", f"Member with ID {id} not found")

        member.suspend(reason)
        await self.session.commit()

    async def activate_member(self, id: str) -> None:
        """Activate a member"""
        member = await self.session.get(MemberModel, id)
        if not member:
            raise BusinessException("MEMBER_NOT_FOUND", f"Member with ID {id} not found")

        member.activate()
        await self.session.commit()

    async def pay_fine(self, dto: PayFineDto) -> None:
        """Record fine payment"""
        member = await self.session.get(MemberModel, dto.member_id)
        if not member:
            raise BusinessException("MEMBER_NOT_FOUND", f"Member with ID {dto.member_id} not found")

        if not member.pay_fine(dto.amount):
            raise BusinessException("INVALID_PAYMENT", "Payment amount exceeds outstanding fines")

        await self.session.commit()

    def _map_to_member_dto(self, member: MemberModel) -> MemberDto:
        """Map member entity to DTO"""
        return MemberDto(
            id=member.id,
            email=member.email,
            first_name=member.first_name,
            last_name=member.last_name,
            phone=member.phone,
            membership_number=member.membership_number,
            membership_date=member.membership_date,
            expiry_date=member.expiry_date,
            status=member.status,
            address=member.address or "",
            city=member.city or "",
            postal_code=member.postal_code or "",
            country=member.country or "",
            date_of_birth=member.date_of_birth,
            max_books_allowed=member.max_books_allowed,
            current_borrowed_count=member.current_borrowed_count,
            total_fines=member.total_fines,
            outstanding_fines=member.outstanding_fines,
            creation_time=member.creation_time or datetime.utcnow(),
            creator_id=member.creator_id,
            last_modification_time=member.last_modification_time,
            last_modifier_id=member.last_modifier_id
        )


class CirculationService(ApplicationService):
    """Circulation service for loans and reservations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def checkout_book(self, dto: CheckoutDto) -> LoanDto:
        """Check out a book to a member"""
        # Get book and member
        book = await self.session.get(BookModel, dto.book_id)
        if not book:
            raise BusinessException("BOOK_NOT_FOUND", f"Book with ID {dto.book_id} not found")

        member = await self.session.get(MemberModel, dto.member_id)
        if not member:
            raise BusinessException("MEMBER_NOT_FOUND", f"Member with ID {dto.member_id} not found")

        # Check if member can borrow
        if not member.can_borrow_books():
            raise BusinessException("CANNOT_BORROW", "Member cannot borrow books at this time")

        # Check if book is available
        if not book.check_out():
            raise BusinessException("BOOK_NOT_AVAILABLE", "Book is not available for checkout")

        # Create loan
        loan = LoanModel(
            book_id=dto.book_id,
            member_id=dto.member_id,
            loan_date=date.today(),
            due_date=date.today() + timedelta(days=dto.loan_days)
        )

        member.borrow_book()

        self.session.add(loan)
        await self.session.commit()
        await self.session.refresh(loan)

        return await self._map_to_loan_dto(loan)

    async def batch_checkout(self, dto: BatchCheckoutDto) -> List[LoanDto]:
        """Check out multiple books to a member"""
        loans = []
        for book_id in dto.book_ids:
            checkout_dto = CheckoutDto(
                book_id=book_id,
                member_id=dto.member_id,
                loan_days=dto.loan_days
            )
            loan = await self.checkout_book(checkout_dto)
            loans.append(loan)
        return loans

    async def return_book(self, loan_id: str, dto: ReturnLoanDto) -> LoanDto:
        """Return a loaned book"""
        loan = await self.session.get(LoanModel, loan_id)
        if not loan:
            raise BusinessException("LOAN_NOT_FOUND", f"Loan with ID {loan_id} not found")

        if loan.status == LoanStatus.RETURNED:
            raise BusinessException("ALREADY_RETURNED", "This loan has already been returned")

        # Get book and member
        book = await self.session.get(BookModel, loan.book_id)
        member = await self.session.get(MemberModel, loan.member_id)

        # Process return
        loan.return_loan(dto.return_date)
        book.return_book()
        member.return_book()

        # Calculate and add fine if overdue
        if loan.fine_amount > Decimal("0.00"):
            member.add_fine(loan.fine_amount)

        # Check for reservations
        reservation = await self.session.scalar(
            select(ReservationModel).where(
                and_(
                    ReservationModel.book_id == loan.book_id,
                    ReservationModel.status == ReservationStatus.PENDING
                )
            ).order_by(ReservationModel.reservation_date)
        )

        if reservation:
            reservation.mark_as_ready()

        await self.session.commit()
        await self.session.refresh(loan)

        return await self._map_to_loan_dto(loan)

    async def renew_loan(self, loan_id: str, dto: RenewLoanDto) -> LoanDto:
        """Renew a loan"""
        loan = await self.session.get(LoanModel, loan_id)
        if not loan:
            raise BusinessException("LOAN_NOT_FOUND", f"Loan with ID {loan_id} not found")

        if not loan.renew(dto.extension_days):
            raise BusinessException("CANNOT_RENEW", "Cannot renew this loan")

        await self.session.commit()
        await self.session.refresh(loan)

        return await self._map_to_loan_dto(loan)

    async def create_reservation(self, dto: CreateReservationDto) -> ReservationDto:
        """Create a book reservation"""
        # Check if book exists
        book = await self.session.get(BookModel, dto.book_id)
        if not book:
            raise BusinessException("BOOK_NOT_FOUND", f"Book with ID {dto.book_id} not found")

        # Check if member exists
        member = await self.session.get(MemberModel, dto.member_id)
        if not member:
            raise BusinessException("MEMBER_NOT_FOUND", f"Member with ID {dto.member_id} not found")

        # Check if book is available
        if book.available_copies > 0:
            raise BusinessException("BOOK_AVAILABLE", "Book is available, no need to reserve")

        # Check for existing reservation
        existing = await self.session.scalar(
            select(ReservationModel).where(
                and_(
                    ReservationModel.member_id == dto.member_id,
                    ReservationModel.book_id == dto.book_id,
                    ReservationModel.status.in_([ReservationStatus.PENDING, ReservationStatus.READY])
                )
            )
        )
        if existing:
            raise BusinessException("DUPLICATE_RESERVATION", "Member already has a reservation for this book")

        reservation = ReservationModel(
            book_id=dto.book_id,
            member_id=dto.member_id,
            reservation_date=date.today()
        )

        self.session.add(reservation)
        await self.session.commit()
        await self.session.refresh(reservation)

        return await self._map_to_reservation_dto(reservation)

    async def _map_to_loan_dto(self, loan: LoanModel) -> LoanDto:
        """Map loan entity to DTO with related data"""
        book = await self.session.get(BookModel, loan.book_id)
        member = await self.session.get(MemberModel, loan.member_id)

        return LoanDto(
            id=loan.id,
            book_id=loan.book_id,
            member_id=loan.member_id,
            loan_date=loan.loan_date,
            due_date=loan.due_date,
            return_date=loan.return_date,
            status=loan.status,
            renewal_count=loan.renewal_count,
            max_renewals=loan.max_renewals,
            fine_amount=loan.fine_amount,
            fine_paid=loan.fine_paid,
            book=BookService(self.session)._map_to_book_dto(book) if book else None,
            member=MemberService(self.session)._map_to_member_dto(member) if member else None,
            creation_time=loan.creation_time or datetime.utcnow(),
            creator_id=loan.creator_id,
            last_modification_time=loan.last_modification_time,
            last_modifier_id=loan.last_modifier_id
        )

    async def _map_to_reservation_dto(self, reservation: ReservationModel) -> ReservationDto:
        """Map reservation entity to DTO with related data"""
        book = await self.session.get(BookModel, reservation.book_id)
        member = await self.session.get(MemberModel, reservation.member_id)

        return ReservationDto(
            id=reservation.id,
            book_id=reservation.book_id,
            member_id=reservation.member_id,
            reservation_date=reservation.reservation_date,
            expiry_date=reservation.expiry_date,
            status=reservation.status,
            notification_sent=reservation.notification_sent,
            pickup_date=reservation.pickup_date,
            book=BookService(self.session)._map_to_book_dto(book) if book else None,
            member=MemberService(self.session)._map_to_member_dto(member) if member else None,
            creation_time=reservation.creation_time or datetime.utcnow(),
            creator_id=reservation.creator_id,
            last_modification_time=reservation.last_modification_time,
            last_modifier_id=reservation.last_modifier_id
        )