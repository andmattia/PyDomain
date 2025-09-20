from sqlalchemy import Column, String, Integer, Boolean, DateTime, Date, Enum as SQLEnum, ForeignKey, Text, Index, Numeric
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import uuid

from domain.entities import BookStatus, MemberStatus, LoanStatus, ReservationStatus

Base = declarative_base()


def generate_uuid():
    return str(uuid.uuid4())


class BookModel(Base):
    __tablename__ = "books"

    id = Column(String, primary_key=True, default=generate_uuid)
    isbn = Column(String(20), unique=True, nullable=False, index=True)
    title = Column(String(500), nullable=False, index=True)
    author = Column(String(200), nullable=False, index=True)
    publisher = Column(String(200), nullable=False)
    publication_year = Column(Integer, nullable=False)
    category = Column(String(100), nullable=False, index=True)
    status = Column(SQLEnum(BookStatus), default=BookStatus.AVAILABLE, nullable=False)
    total_copies = Column(Integer, default=1, nullable=False)
    available_copies = Column(Integer, default=1, nullable=False)
    location = Column(String(100))
    description = Column(Text)
    cover_image_url = Column(String(500))
    language = Column(String(50), default="English")
    pages = Column(Integer)
    edition = Column(String(50))

    # Audit fields
    creation_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    creator_id = Column(String(100))
    last_modification_time = Column(DateTime, onupdate=datetime.utcnow)
    last_modifier_id = Column(String(100))
    is_deleted = Column(Boolean, default=False, nullable=False)
    deletion_time = Column(DateTime)
    deleter_id = Column(String(100))

    # Relationships
    loans = relationship("LoanModel", back_populates="book")
    reservations = relationship("ReservationModel", back_populates="book")

    def check_out(self) -> bool:
        """Check out a book (decrease available copies)"""
        if self.available_copies > 0 and self.status == BookStatus.AVAILABLE:
            self.available_copies -= 1
            if self.available_copies == 0:
                self.status = BookStatus.CHECKED_OUT
            return True
        return False

    def return_book(self) -> None:
        """Return a book (increase available copies)"""
        if self.available_copies < self.total_copies:
            self.available_copies += 1
            if self.status == BookStatus.CHECKED_OUT and self.available_copies > 0:
                self.status = BookStatus.AVAILABLE

    __table_args__ = (
        Index('ix_books_title_author', 'title', 'author'),
        Index('ix_books_category_status', 'category', 'status'),
    )


class MemberModel(Base):
    __tablename__ = "members"

    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False)
    membership_number = Column(String(20), unique=True, nullable=False, index=True)
    membership_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=False)
    status = Column(SQLEnum(MemberStatus), default=MemberStatus.ACTIVE, nullable=False)
    address = Column(String(500))
    city = Column(String(100))
    postal_code = Column(String(20))
    country = Column(String(100))
    date_of_birth = Column(Date)
    max_books_allowed = Column(Integer, default=5, nullable=False)
    current_borrowed_count = Column(Integer, default=0, nullable=False)
    total_fines = Column(Numeric(10, 2), default=0, nullable=False)
    outstanding_fines = Column(Numeric(10, 2), default=0, nullable=False)

    # Audit fields
    creation_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    creator_id = Column(String(100))
    last_modification_time = Column(DateTime, onupdate=datetime.utcnow)
    last_modifier_id = Column(String(100))
    is_deleted = Column(Boolean, default=False, nullable=False)
    deletion_time = Column(DateTime)
    deleter_id = Column(String(100))

    # Relationships
    loans = relationship("LoanModel", back_populates="member")
    reservations = relationship("ReservationModel", back_populates="member")

    def can_borrow_books(self) -> bool:
        """Check if member can borrow books"""
        return (
            self.status == MemberStatus.ACTIVE and
            self.current_borrowed_count < self.max_books_allowed and
            self.outstanding_fines == 0
        )

    def borrow_book(self) -> None:
        """Increment the current borrowed count"""
        self.current_borrowed_count += 1

    def return_book(self) -> None:
        """Decrement the current borrowed count"""
        if self.current_borrowed_count > 0:
            self.current_borrowed_count -= 1

    __table_args__ = (
        Index('ix_members_name', 'first_name', 'last_name'),
        Index('ix_members_status_expiry', 'status', 'expiry_date'),
    )


class LoanModel(Base):
    __tablename__ = "loans"

    id = Column(String, primary_key=True, default=generate_uuid)
    book_id = Column(String, ForeignKey("books.id"), nullable=False, index=True)
    member_id = Column(String, ForeignKey("members.id"), nullable=False, index=True)
    loan_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False, index=True)
    return_date = Column(Date)
    status = Column(SQLEnum(LoanStatus), default=LoanStatus.ACTIVE, nullable=False, index=True)
    renewal_count = Column(Integer, default=0, nullable=False)
    max_renewals = Column(Integer, default=2, nullable=False)
    fine_amount = Column(Numeric(10, 2), default=0, nullable=False)
    fine_paid = Column(Boolean, default=False, nullable=False)

    # Audit fields
    creation_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    creator_id = Column(String(100))
    last_modification_time = Column(DateTime, onupdate=datetime.utcnow)
    last_modifier_id = Column(String(100))

    # Relationships
    book = relationship("BookModel", back_populates="loans")
    member = relationship("MemberModel", back_populates="loans")

    __table_args__ = (
        Index('ix_loans_status_due_date', 'status', 'due_date'),
        Index('ix_loans_member_status', 'member_id', 'status'),
    )


class ReservationModel(Base):
    __tablename__ = "reservations"

    id = Column(String, primary_key=True, default=generate_uuid)
    book_id = Column(String, ForeignKey("books.id"), nullable=False, index=True)
    member_id = Column(String, ForeignKey("members.id"), nullable=False, index=True)
    reservation_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=False, index=True)
    status = Column(SQLEnum(ReservationStatus), default=ReservationStatus.PENDING, nullable=False, index=True)
    notification_sent = Column(Boolean, default=False, nullable=False)
    pickup_date = Column(Date)

    # Audit fields
    creation_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    creator_id = Column(String(100))
    last_modification_time = Column(DateTime, onupdate=datetime.utcnow)
    last_modifier_id = Column(String(100))

    # Relationships
    book = relationship("BookModel", back_populates="reservations")
    member = relationship("MemberModel", back_populates="reservations")

    __table_args__ = (
        Index('ix_reservations_status_expiry', 'status', 'expiry_date'),
        Index('ix_reservations_book_status', 'book_id', 'status'),
    )