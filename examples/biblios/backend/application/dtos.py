from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any, Generic, TypeVar
from pydantic import BaseModel, Field, EmailStr
from pydomain.ddd.application import EntityDto, AuditedEntityDto

# Type variable for generic DTOs
T = TypeVar('T')

class PagedAndSortedResultRequestDto(BaseModel):
    skip: int = 0
    limit: int = 10
    sort_by: Optional[str] = None
    sort_desc: bool = False

from domain.entities import BookStatus, MemberStatus, LoanStatus, ReservationStatus


# Book DTOs
class BookDto(AuditedEntityDto[str]):
    isbn: str = Field(..., description="ISBN")
    title: str = Field(..., description="Title")
    author: str = Field(..., description="Author")
    publisher: str = Field(..., description="Publisher")
    publication_year: int = Field(..., description="Publication year")
    category: BookCategory = Field(..., description="Category")
    status: BookStatus = Field(BookStatus.AVAILABLE, description="Status")
    total_copies: int = Field(1, description="Total copies")
    available_copies: int = Field(1, description="Available copies")
    location: str = Field("", description="Location in library")
    description: str = Field("", description="Description")
    cover_image_url: str = Field("", description="Cover image URL")
    language: str = Field("English", description="Language")
    pages: int = Field(0, description="Number of pages")
    edition: str = Field("1st", description="Edition")
    
    # Override id to be required for this specific DTO
    id: str = Field(..., description="Book identifier")


class CreateBookDto(BaseModel):
    isbn: str
    title: str
    author: str
    publisher: str
    publication_year: int
    category: str
    total_copies: int = 1
    location: Optional[str] = None
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    language: str = "English"
    pages: Optional[int] = None
    edition: Optional[str] = None


class UpdateBookDto(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    publication_year: Optional[int] = None
    category: Optional[str] = None
    total_copies: Optional[int] = None
    location: Optional[str] = None
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    language: Optional[str] = None
    pages: Optional[int] = None
    edition: Optional[str] = None


class BookSearchDto(PagedAndSortedResultRequestDto):
    title: Optional[str] = None
    author: Optional[str] = None
    isbn: Optional[str] = None
    category: Optional[str] = None
    status: Optional[BookStatus] = None


# Member DTOs
class MemberDto(AuditedEntityDto[str]):
    email: EmailStr = Field(..., description="Member email")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    phone: str = Field(..., description="Phone number")
    membership_number: str = Field(..., description="Unique membership number")
    membership_date: date = Field(..., description="Membership start date")
    expiry_date: date = Field(..., description="Membership expiry date")
    status: MemberStatus = Field(MemberStatus.ACTIVE, description="Member status")
    address: str = Field("", description="Street address")
    city: str = Field("", description="City")
    postal_code: str = Field("", description="Postal code")
    country: str = Field("", description="Country")
    date_of_birth: Optional[date] = None
    max_books_allowed: int = Field(5, description="Maximum books allowed")
    current_borrowed_count: int = Field(0, description="Currently borrowed books")
    total_fines: Decimal = Field(Decimal("0.00"), description="Total fines")
    outstanding_fines: Decimal = Field(Decimal("0.00"), description="Outstanding fines")
    
    # Override id to be required for this specific DTO
    id: str = Field(..., description="Member identifier")


class CreateMemberDto(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    phone: str
    address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    date_of_birth: Optional[date] = None


class UpdateMemberDto(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    date_of_birth: Optional[date] = None


class MemberSearchDto(PagedAndSortedResultRequestDto):
    name: Optional[str] = None
    email: Optional[str] = None
    membership_number: Optional[str] = None
    status: Optional[MemberStatus] = None


# Loan DTOs
class LoanDto(AuditedEntityDto[str]):
    book_id: str = Field(..., description="Book ID")
    member_id: str = Field(..., description="Member ID")
    loan_date: date = Field(..., description="Loan date")
    due_date: date = Field(..., description="Due date")
    return_date: Optional[date] = Field(None, description="Return date")
    status: LoanStatus = Field(LoanStatus.ACTIVE, description="Loan status")
    renewal_count: int = Field(0, description="Number of renewals")
    max_renewals: int = Field(2, description="Maximum renewals allowed")
    fine_amount: Decimal = Field(Decimal("0.00"), description="Fine amount")
    fine_paid: bool = Field(False, description="Fine payment status")
    
    # Override id to be required for this specific DTO
    id: str = Field(..., description="Loan identifier")

    # Related data
    book: Optional[BookDto] = None
    member: Optional[MemberDto] = None


class CreateLoanDto(BaseModel):
    book_id: str
    member_id: str
    loan_days: int = Field(14, description="Number of days for loan")


class ReturnLoanDto(BaseModel):
    return_date: Optional[date] = None


class RenewLoanDto(BaseModel):
    extension_days: int = Field(14, description="Number of days to extend")


class LoanSearchDto(PagedAndSortedResultRequestDto):
    member_id: Optional[str] = None
    book_id: Optional[str] = None
    status: Optional[LoanStatus] = None
    overdue_only: bool = False


# Reservation DTOs
class ReservationDto(AuditedEntityDto[str]):
    book_id: str = Field(..., description="Book ID")
    member_id: str = Field(..., description="Member ID")
    reservation_date: date = Field(..., description="Reservation date")
    expiry_date: date = Field(..., description="Expiry date")
    status: ReservationStatus = Field(ReservationStatus.PENDING, description="Status")
    notification_sent: bool = Field(False, description="Notification sent")
    pickup_date: Optional[date] = Field(None, description="Pickup date")
    
    # Override id to be required for this specific DTO
    id: str = Field(..., description="Reservation identifier")

    # Related data
    book: Optional[BookDto] = None
    member: Optional[MemberDto] = None


class CreateReservationDto(BaseModel):
    book_id: str
    member_id: str


class ReservationSearchDto(PagedAndSortedResultRequestDto):
    member_id: Optional[str] = None
    book_id: Optional[str] = None
    status: Optional[ReservationStatus] = None


# Statistics DTOs
class LibraryStatisticsDto(BaseModel):
    total_books: int
    total_members: int
    active_loans: int
    overdue_loans: int
    pending_reservations: int
    total_fines_collected: Decimal
    outstanding_fines: Decimal
    books_by_category: dict[str, int]
    popular_books: List[dict]
    top_borrowers: List[dict]


class MemberStatisticsDto(BaseModel):
    total_books_borrowed: int
    current_loans: int
    overdue_loans: int
    total_fines: Decimal
    outstanding_fines: Decimal
    reservation_count: int
    favorite_categories: List[str]
    borrowing_history: List[LoanDto]


# Transaction DTOs
class PayFineDto(BaseModel):
    member_id: str
    amount: Decimal
    payment_method: str = Field("cash", description="Payment method")
    notes: Optional[str] = None


class CheckoutDto(BaseModel):
    book_id: str
    member_id: str
    loan_days: int = 14


class BatchCheckoutDto(BaseModel):
    member_id: str
    book_ids: List[str]
    loan_days: int = 14