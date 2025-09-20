from typing import Any, Dict, List, Optional, TypeVar, Generic, Union
from datetime import datetime
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import uuid
from enum import Enum


T = TypeVar('T')
TKey = TypeVar('TKey')


class DomainEvent:
    """Base class for domain events"""

    def __init__(self) -> None:
        self.event_id = str(uuid.uuid4())
        self.event_time = datetime.utcnow()
        self.event_type = self.__class__.__name__


class Entity(ABC, Generic[TKey]):
    """Base entity class"""

    def __init__(self, id: Optional[TKey] = None) -> None:
        self.id = id
        self._domain_events: List[DomainEvent] = []

    def add_domain_event(self, event: DomainEvent) -> None:
        """Add a domain event"""
        self._domain_events.append(event)

    def remove_domain_event(self, event: DomainEvent) -> None:
        """Remove a domain event"""
        if event in self._domain_events:
            self._domain_events.remove(event)

    def clear_domain_events(self) -> None:
        """Clear all domain events"""
        self._domain_events.clear()

    def get_domain_events(self) -> List[DomainEvent]:
        """Get all domain events"""
        return self._domain_events.copy()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entity):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)


class AggregateRoot(Entity[TKey]):
    """Base aggregate root class"""

    def __init__(self, id: Optional[TKey] = None) -> None:
        super().__init__(id)
        self.concurrency_stamp = str(uuid.uuid4())
        self.extra_properties: Dict[str, Any] = {}

    def set_concurrency_stamp(self) -> None:
        """Update the concurrency stamp"""
        self.concurrency_stamp = str(uuid.uuid4())


class AuditedEntity(Entity[TKey]):
    """Entity with audit fields"""

    def __init__(self, id: Optional[TKey] = None) -> None:
        super().__init__(id)
        self.creation_time: Optional[datetime] = None
        self.creator_id: Optional[str] = None
        self.last_modification_time: Optional[datetime] = None
        self.last_modifier_id: Optional[str] = None


class FullAuditedEntity(AuditedEntity[TKey]):
    """Entity with full audit including deletion"""

    def __init__(self, id: Optional[TKey] = None) -> None:
        super().__init__(id)
        self.is_deleted = False
        self.deletion_time: Optional[datetime] = None
        self.deleter_id: Optional[str] = None


class AuditedAggregateRoot(AggregateRoot[TKey], AuditedEntity[TKey]):
    """Aggregate root with audit fields"""

    def __init__(self, id: Optional[TKey] = None) -> None:
        AggregateRoot.__init__(self, id)
        self.creation_time: Optional[datetime] = None
        self.creator_id: Optional[str] = None
        self.last_modification_time: Optional[datetime] = None
        self.last_modifier_id: Optional[str] = None


class FullAuditedAggregateRoot(AuditedAggregateRoot[TKey]):
    """Aggregate root with full audit including deletion"""

    def __init__(self, id: Optional[TKey] = None) -> None:
        super().__init__(id)
        self.is_deleted = False
        self.deletion_time: Optional[datetime] = None
        self.deleter_id: Optional[str] = None


@dataclass
class ValueObject:
    """Base value object class"""

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.__dict__ == other.__dict__

    def __hash__(self) -> int:
        return hash(tuple(sorted(self.__dict__.items())))


class IRepository(ABC, Generic[T, TKey]):
    """Base repository interface"""

    @abstractmethod
    async def get_async(self, id: TKey) -> Optional[T]:
        """Get entity by id"""
        pass

    @abstractmethod
    async def get_list_async(self, skip: int = 0, max_result_count: int = 10) -> List[T]:
        """Get list of entities"""
        pass

    @abstractmethod
    async def get_count_async(self) -> int:
        """Get count of entities"""
        pass

    @abstractmethod
    async def insert_async(self, entity: T, auto_save: bool = False) -> T:
        """Insert entity"""
        pass

    @abstractmethod
    async def update_async(self, entity: T, auto_save: bool = False) -> T:
        """Update entity"""
        pass

    @abstractmethod
    async def delete_async(self, entity: T, auto_save: bool = False) -> None:
        """Delete entity"""
        pass


class IUnitOfWork(ABC):
    """Unit of Work interface"""

    @abstractmethod
    async def save_changes_async(self) -> None:
        """Save all changes"""
        pass

    @abstractmethod
    async def rollback_async(self) -> None:
        """Rollback changes"""
        pass

    @abstractmethod
    async def begin_transaction_async(self) -> None:
        """Begin transaction"""
        pass

    @abstractmethod
    async def commit_transaction_async(self) -> None:
        """Commit transaction"""
        pass


class DomainService(ABC):
    """Base domain service"""

    pass


class Specification(ABC, Generic[T]):
    """Specification pattern implementation"""

    @abstractmethod
    def is_satisfied_by(self, entity: T) -> bool:
        """Check if entity satisfies the specification"""
        pass

    def and_(self, other: 'Specification[T]') -> 'AndSpecification[T]':
        """Combine with AND operation"""
        return AndSpecification(self, other)

    def or_(self, other: 'Specification[T]') -> 'OrSpecification[T]':
        """Combine with OR operation"""
        return OrSpecification(self, other)

    def not_(self) -> 'NotSpecification[T]':
        """Negate the specification"""
        return NotSpecification(self)


class AndSpecification(Specification[T]):
    """AND specification"""

    def __init__(self, left: Specification[T], right: Specification[T]) -> None:
        self.left = left
        self.right = right

    def is_satisfied_by(self, entity: T) -> bool:
        return self.left.is_satisfied_by(entity) and self.right.is_satisfied_by(entity)


class OrSpecification(Specification[T]):
    """OR specification"""

    def __init__(self, left: Specification[T], right: Specification[T]) -> None:
        self.left = left
        self.right = right

    def is_satisfied_by(self, entity: T) -> bool:
        return self.left.is_satisfied_by(entity) or self.right.is_satisfied_by(entity)


class NotSpecification(Specification[T]):
    """NOT specification"""

    def __init__(self, spec: Specification[T]) -> None:
        self.spec = spec

    def is_satisfied_by(self, entity: T) -> bool:
        return not self.spec.is_satisfied_by(entity)