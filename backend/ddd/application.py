from typing import Any, Dict, List, Optional, TypeVar, Generic, Type
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pydantic import BaseModel, Field
from datetime import datetime
import math


T = TypeVar('T')
TDto = TypeVar('TDto', bound=BaseModel)
TKey = TypeVar('TKey')


class IApplicationService(ABC):
    """Base application service interface"""
    pass


class ApplicationService(IApplicationService):
    """Base application service implementation"""
    pass


class PagedResultDto(BaseModel, Generic[T]):
    """Paged result DTO"""
    total_count: int = Field(description="Total count of items")
    items: List[T] = Field(default_factory=list, description="Items in current page")
    skip: int = Field(default=0, description="Number of items skipped")
    max_result_count: int = Field(default=10, description="Maximum items per page")

    @property
    def has_next(self) -> bool:
        """Check if there's a next page"""
        return (self.skip + self.max_result_count) < self.total_count

    @property
    def has_previous(self) -> bool:
        """Check if there's a previous page"""
        return self.skip > 0

    @property
    def total_pages(self) -> int:
        """Get total number of pages"""
        if self.max_result_count <= 0:
            return 0
        return math.ceil(self.total_count / self.max_result_count)

    @property
    def current_page(self) -> int:
        """Get current page number (1-based)"""
        if self.max_result_count <= 0:
            return 0
        return (self.skip // self.max_result_count) + 1


class PagedAndSortedResultRequestDto(BaseModel):
    """Request DTO for paged and sorted results"""
    skip: int = Field(default=0, ge=0, description="Number of items to skip")
    max_result_count: int = Field(default=10, ge=1, le=1000, description="Maximum items per page")
    sorting: Optional[str] = Field(default=None, description="Sorting expression")


class EntityDto(BaseModel, Generic[TKey]):
    """Base entity DTO"""
    id: Optional[TKey] = Field(default=None, description="Entity ID")


class AuditedEntityDto(EntityDto[TKey]):
    """Audited entity DTO"""
    creation_time: Optional[datetime] = Field(default=None, description="Creation time")
    creator_id: Optional[str] = Field(default=None, description="Creator ID")
    last_modification_time: Optional[datetime] = Field(default=None, description="Last modification time")
    last_modifier_id: Optional[str] = Field(default=None, description="Last modifier ID")


class FullAuditedEntityDto(AuditedEntityDto[TKey]):
    """Full audited entity DTO"""
    is_deleted: bool = Field(default=False, description="Is deleted")
    deletion_time: Optional[datetime] = Field(default=None, description="Deletion time")
    deleter_id: Optional[str] = Field(default=None, description="Deleter ID")


class ICrudAppService(ABC, Generic[TDto, TKey]):
    """CRUD application service interface"""

    @abstractmethod
    async def get_async(self, id: TKey) -> TDto:
        """Get entity by ID"""
        pass

    @abstractmethod
    async def get_list_async(self, input_dto: PagedAndSortedResultRequestDto) -> PagedResultDto[TDto]:
        """Get paged list"""
        pass

    @abstractmethod
    async def create_async(self, input_dto: TDto) -> TDto:
        """Create entity"""
        pass

    @abstractmethod
    async def update_async(self, id: TKey, input_dto: TDto) -> TDto:
        """Update entity"""
        pass

    @abstractmethod
    async def delete_async(self, id: TKey) -> None:
        """Delete entity"""
        pass


class CrudAppService(ApplicationService, ICrudAppService[TDto, TKey]):
    """Base CRUD application service"""

    def __init__(self, repository: Any) -> None:
        self.repository = repository

    async def get_async(self, id: TKey) -> TDto:
        """Get entity by ID"""
        entity = await self.repository.get_async(id)
        if not entity:
            raise ValueError(f"Entity with ID {id} not found")
        return await self.map_to_dto(entity)

    async def get_list_async(self, input_dto: PagedAndSortedResultRequestDto) -> PagedResultDto[TDto]:
        """Get paged list"""
        total_count = await self.repository.get_count_async()
        items = await self.repository.get_list_async(
            skip=input_dto.skip,
            max_result_count=input_dto.max_result_count
        )

        dto_items = [await self.map_to_dto(item) for item in items]

        return PagedResultDto(
            total_count=total_count,
            items=dto_items,
            skip=input_dto.skip,
            max_result_count=input_dto.max_result_count
        )

    async def create_async(self, input_dto: TDto) -> TDto:
        """Create entity"""
        entity = await self.map_to_entity(input_dto)
        entity = await self.repository.insert_async(entity, auto_save=True)
        return await self.map_to_dto(entity)

    async def update_async(self, id: TKey, input_dto: TDto) -> TDto:
        """Update entity"""
        entity = await self.repository.get_async(id)
        if not entity:
            raise ValueError(f"Entity with ID {id} not found")

        await self.map_to_existing_entity(input_dto, entity)
        entity = await self.repository.update_async(entity, auto_save=True)
        return await self.map_to_dto(entity)

    async def delete_async(self, id: TKey) -> None:
        """Delete entity"""
        entity = await self.repository.get_async(id)
        if not entity:
            raise ValueError(f"Entity with ID {id} not found")
        await self.repository.delete_async(entity, auto_save=True)

    @abstractmethod
    async def map_to_dto(self, entity: Any) -> TDto:
        """Map entity to DTO"""
        pass

    @abstractmethod
    async def map_to_entity(self, dto: TDto) -> Any:
        """Map DTO to entity"""
        pass

    @abstractmethod
    async def map_to_existing_entity(self, dto: TDto, entity: Any) -> None:
        """Map DTO to existing entity"""
        pass


class IAsyncCrudAppService(ICrudAppService[TDto, TKey]):
    """Async CRUD application service interface"""
    pass


@dataclass
class ValidationError:
    """Validation error"""
    member: str
    message: str


class ValidationException(Exception):
    """Validation exception"""

    def __init__(self, message: str, validation_errors: Optional[List[ValidationError]] = None) -> None:
        super().__init__(message)
        self.validation_errors = validation_errors or []


class BusinessException(Exception):
    """Business exception"""

    def __init__(self, code: str, message: str, details: Optional[str] = None) -> None:
        super().__init__(message)
        self.code = code
        self.details = details