from datetime import datetime, date, timedelta
from typing import Optional, List
from decimal import Decimal
from enum import Enum
import uuid

# Base domain classes
from typing import Generic, TypeVar, List
from datetime import datetime

T = TypeVar('T')

class DomainEvent:
    """Base domain event class"""
    def __init__(self):
        self.occurred_on = datetime.utcnow()
        self.event_id = str(uuid.uuid4())

class Entity(Generic[T]):
    """Base entity class"""
    def __init__(self, id: T):
        self.id = id
        self._domain_events: List[DomainEvent] = []
    
    def add_domain_event(self, event: DomainEvent) -> None:
        """Add domain event"""
        self._domain_events.append(event)
    
    def clear_domain_events(self) -> List[DomainEvent]:
        """Clear and return domain events"""
        events = self._domain_events.copy()
        self._domain_events.clear()
        return events

class AuditedEntity(Entity[T]):
    """Audited entity with creation and modification tracking"""
    def __init__(self, id: T):
        super().__init__(id)
        self.creation_time = datetime.utcnow()
        self.creator_user_id: Optional[str] = None
        self.last_modification_time: Optional[datetime] = None
        self.last_modifier_user_id: Optional[str] = None

class FullAuditedAggregateRoot(AuditedEntity[T]):
    """Full audited aggregate root with soft delete"""
    def __init__(self, id: T):
        super().__init__(id)
        self.is_deleted = False
        self.deletion_time: Optional[datetime] = None
        self.deleter_user_id: Optional[str] = None

class ValueObject:
    """Base value object class"""
    pass


class BookStatus(Enum):
    AVAILABLE = "available"
    CHECKED_OUT = "checked_out"
    RESERVED = "reserved"
    LOST = "lost"
    DAMAGED = "damaged"
    IN_REPAIR = "in_repair"


class MemberStatus(Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    EXPIRED = "expired"
    BLACKLISTED = "blacklisted"


class LoanStatus(Enum):
    ACTIVE = "active"
    RETURNED = "returned"
    OVERDUE = "overdue"
    LOST = "lost"


class ReservationStatus(Enum):
    PENDING = "pending"
    READY = "ready"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    FULFILLED = "fulfilled"


class Book(FullAuditedAggregateRoot[str]):
    """Book entity representing a book in the library"""

    def __init__(
        self,
        isbn: str,
        title: str,
        author: str,
        publisher: str,
        publication_year: int,
        category: str,
        id: Optional[str] = None
    ):
        super().__init__(id or str(uuid.uuid4()))
        self.isbn = isbn
        self.title = title
        self.author = author
        self.publisher = publisher
        self.publication_year = publication_year
        self.category = category
        self.status = BookStatus.AVAILABLE
        self.total_copies = 1
        self.available_copies = 1
        self.location = ""
        self.description = ""
        self.cover_image_url = ""
        self.language = "English"
        self.pages = 0
        self.edition = "1st"

    def check_out(self) -> bool:
        """Mark book as checked out"""
        if self.available_copies > 0:
            self.available_copies -= 1
            if self.available_copies == 0:
                self.status = BookStatus.CHECKED_OUT
            self.add_domain_event(BookCheckedOutEvent(self.id, self.isbn, self.title))
            return True
        return False

    def return_book(self) -> None:
        """Return book to library"""
        self.available_copies += 1
        if self.available_copies > 0:
            self.status = BookStatus.AVAILABLE
        self.add_domain_event(BookReturnedEvent(self.id, self.isbn, self.title))

    def mark_as_lost(self) -> None:
        """Mark book as lost"""
        self.status = BookStatus.LOST
        self.add_domain_event(BookMarkedAsLostEvent(self.id, self.isbn, self.title))

    def update_status(self, status: BookStatus) -> None:
        """Update book status"""
        old_status = self.status
        self.status = status
        self.add_domain_event(BookStatusChangedEvent(self.id, old_status, status))


class Member(FullAuditedAggregateRoot[str]):
    """Library member entity"""

    def __init__(
        self,
        email: str,
        first_name: str,
        last_name: str,
        phone: str,
        id: Optional[str] = None
    ):
        super().__init__(id or str(uuid.uuid4()))
        self.email = email
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.membership_number = self._generate_membership_number()
        self.membership_date = date.today()
        self.expiry_date = date.today() + timedelta(days=365)
        self.status = MemberStatus.ACTIVE
        self.address = ""
        self.city = ""
        self.postal_code = ""
        self.country = ""
        self.date_of_birth: Optional[date] = None
        self.max_books_allowed = 5
        self.current_borrowed_count = 0
        self.total_fines = Decimal("0.00")
        self.outstanding_fines = Decimal("0.00")

    def _generate_membership_number(self) -> str:
        """Generate unique membership number"""
        return f"MEM{datetime.now().strftime('%Y%m')}{uuid.uuid4().hex[:6].upper()}"

    @property
    def full_name(self) -> str:
        """Get member's full name"""
        return f"{self.first_name} {self.last_name}"

    def can_borrow_books(self) -> bool:
        """Check if member can borrow more books"""
        return (
            self.status == MemberStatus.ACTIVE and
            self.current_borrowed_count < self.max_books_allowed and
            self.outstanding_fines == Decimal("0.00") and
            self.expiry_date >= date.today()
        )

    def borrow_book(self) -> bool:
        """Record book borrowing"""
        if self.can_borrow_books():
            self.current_borrowed_count += 1
            return True
        return False

    def return_book(self) -> None:
        """Record book return"""
        if self.current_borrowed_count > 0:
            self.current_borrowed_count -= 1

    def suspend(self, reason: str) -> None:
        """Suspend member account"""
        self.status = MemberStatus.SUSPENDED
        self.add_domain_event(MemberSuspendedEvent(self.id, self.full_name, reason))

    def activate(self) -> None:
        """Activate member account"""
        self.status = MemberStatus.ACTIVE
        self.add_domain_event(MemberActivatedEvent(self.id, self.full_name))

    def add_fine(self, amount: Decimal) -> None:
        """Add fine to member account"""
        self.total_fines += amount
        self.outstanding_fines += amount
        self.add_domain_event(FineAddedEvent(self.id, self.full_name, amount))

    def pay_fine(self, amount: Decimal) -> bool:
        """Pay outstanding fines"""
        if amount <= self.outstanding_fines:
            self.outstanding_fines -= amount
            self.add_domain_event(FinePaidEvent(self.id, self.full_name, amount))
            return True
        return False


class Loan(AuditedEntity[str]):
    """Loan entity representing a book loan"""

    def __init__(
        self,
        book_id: str,
        member_id: str,
        loan_date: date,
        due_date: date,
        id: Optional[str] = None
    ):
        super().__init__(id or str(uuid.uuid4()))
        self.book_id = book_id
        self.member_id = member_id
        self.loan_date = loan_date
        self.due_date = due_date
        self.return_date: Optional[date] = None
        self.status = LoanStatus.ACTIVE
        self.renewal_count = 0
        self.max_renewals = 2
        self.fine_amount = Decimal("0.00")
        self.fine_paid = False

    def is_overdue(self) -> bool:
        """Check if loan is overdue"""
        if self.status == LoanStatus.RETURNED:
            return False
        return date.today() > self.due_date

    def calculate_fine(self, daily_fine_rate: Decimal = Decimal("0.50")) -> Decimal:
        """Calculate fine for overdue loan"""
        if not self.is_overdue():
            return Decimal("0.00")

        days_overdue = (date.today() - self.due_date).days
        return daily_fine_rate * days_overdue

    def renew(self, extension_days: int = 14) -> bool:
        """Renew the loan"""
        if self.renewal_count < self.max_renewals and not self.is_overdue():
            self.due_date = self.due_date + timedelta(days=extension_days)
            self.renewal_count += 1
            self.add_domain_event(LoanRenewedEvent(self.id, self.book_id, self.member_id, self.due_date))
            return True
        return False

    def return_loan(self, return_date: Optional[date] = None) -> None:
        """Mark loan as returned"""
        self.return_date = return_date or date.today()
        self.status = LoanStatus.RETURNED

        if self.return_date > self.due_date:
            days_overdue = (self.return_date - self.due_date).days
            self.fine_amount = self.calculate_fine()

        self.add_domain_event(BookReturnedEvent(self.book_id, "", ""))


class Reservation(AuditedEntity[str]):
    """Reservation entity for books"""

    def __init__(
        self,
        book_id: str,
        member_id: str,
        reservation_date: date,
        id: Optional[str] = None
    ):
        super().__init__(id or str(uuid.uuid4()))
        self.book_id = book_id
        self.member_id = member_id
        self.reservation_date = reservation_date
        self.expiry_date = reservation_date + timedelta(days=3)
        self.status = ReservationStatus.PENDING
        self.notification_sent = False
        self.pickup_date: Optional[date] = None

    def mark_as_ready(self) -> None:
        """Mark reservation as ready for pickup"""
        self.status = ReservationStatus.READY
        self.expiry_date = date.today() + timedelta(days=3)
        self.add_domain_event(ReservationReadyEvent(self.id, self.book_id, self.member_id))

    def cancel(self) -> None:
        """Cancel reservation"""
        self.status = ReservationStatus.CANCELLED
        self.add_domain_event(ReservationCancelledEvent(self.id, self.book_id, self.member_id))

    def fulfill(self) -> None:
        """Fulfill reservation"""
        self.status = ReservationStatus.FULFILLED
        self.pickup_date = date.today()
        self.add_domain_event(ReservationFulfilledEvent(self.id, self.book_id, self.member_id))

    def is_expired(self) -> bool:
        """Check if reservation has expired"""
        return date.today() > self.expiry_date and self.status == ReservationStatus.READY


# Domain Events
class BookCheckedOutEvent(DomainEvent):
    def __init__(self, book_id: str, isbn: str, title: str):
        super().__init__()
        self.book_id = book_id
        self.isbn = isbn
        self.title = title


class BookReturnedEvent(DomainEvent):
    def __init__(self, book_id: str, isbn: str, title: str):
        super().__init__()
        self.book_id = book_id
        self.isbn = isbn
        self.title = title


class BookMarkedAsLostEvent(DomainEvent):
    def __init__(self, book_id: str, isbn: str, title: str):
        super().__init__()
        self.book_id = book_id
        self.isbn = isbn
        self.title = title


class BookStatusChangedEvent(DomainEvent):
    def __init__(self, book_id: str, old_status: BookStatus, new_status: BookStatus):
        super().__init__()
        self.book_id = book_id
        self.old_status = old_status
        self.new_status = new_status


class MemberSuspendedEvent(DomainEvent):
    def __init__(self, member_id: str, member_name: str, reason: str):
        super().__init__()
        self.member_id = member_id
        self.member_name = member_name
        self.reason = reason


class MemberActivatedEvent(DomainEvent):
    def __init__(self, member_id: str, member_name: str):
        super().__init__()
        self.member_id = member_id
        self.member_name = member_name


class FineAddedEvent(DomainEvent):
    def __init__(self, member_id: str, member_name: str, amount: Decimal):
        super().__init__()
        self.member_id = member_id
        self.member_name = member_name
        self.amount = amount


class FinePaidEvent(DomainEvent):
    def __init__(self, member_id: str, member_name: str, amount: Decimal):
        super().__init__()
        self.member_id = member_id
        self.member_name = member_name
        self.amount = amount


class LoanRenewedEvent(DomainEvent):
    def __init__(self, loan_id: str, book_id: str, member_id: str, new_due_date: date):
        super().__init__()
        self.loan_id = loan_id
        self.book_id = book_id
        self.member_id = member_id
        self.new_due_date = new_due_date


class ReservationReadyEvent(DomainEvent):
    def __init__(self, reservation_id: str, book_id: str, member_id: str):
        super().__init__()
        self.reservation_id = reservation_id
        self.book_id = book_id
        self.member_id = member_id


class ReservationCancelledEvent(DomainEvent):
    def __init__(self, reservation_id: str, book_id: str, member_id: str):
        super().__init__()
        self.reservation_id = reservation_id
        self.book_id = book_id
        self.member_id = member_id


class ReservationFulfilledEvent(DomainEvent):
    def __init__(self, reservation_id: str, book_id: str, member_id: str):
        super().__init__()
        self.reservation_id = reservation_id
        self.book_id = book_id
        self.member_id = member_id