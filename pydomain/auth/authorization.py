from typing import List, Optional, Dict, Any, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum
import fnmatch


class PermissionGrantType(Enum):
    """Permission grant type"""
    ALLOW = "allow"
    DENY = "deny"


@dataclass
class Permission:
    """Permission definition"""
    name: str
    display_name: str
    description: Optional[str] = None
    parent: Optional[str] = None
    is_enabled: bool = True


@dataclass
class PermissionGrant:
    """Permission grant"""
    permission_name: str
    provider_name: str
    provider_key: str
    grant_type: PermissionGrantType = PermissionGrantType.ALLOW


@dataclass
class Role:
    """Role definition"""
    name: str
    display_name: str
    description: Optional[str] = None
    permissions: List[str] = field(default_factory=list)
    is_default: bool = False
    is_public: bool = False


class IPermissionChecker(ABC):
    """Permission checker interface"""

    @abstractmethod
    async def is_granted_async(self, permission_name: str, user_id: Optional[str] = None) -> bool:
        """Check if permission is granted"""
        pass

    @abstractmethod
    async def is_granted_any_async(self, permission_names: List[str], user_id: Optional[str] = None) -> bool:
        """Check if any permission is granted"""
        pass

    @abstractmethod
    async def is_granted_all_async(self, permission_names: List[str], user_id: Optional[str] = None) -> bool:
        """Check if all permissions are granted"""
        pass


class IPermissionStore(ABC):
    """Permission store interface"""

    @abstractmethod
    async def get_permissions_async(self) -> List[Permission]:
        """Get all permissions"""
        pass

    @abstractmethod
    async def get_permission_async(self, name: str) -> Optional[Permission]:
        """Get permission by name"""
        pass

    @abstractmethod
    async def get_grants_async(self, provider_name: str, provider_key: str) -> List[PermissionGrant]:
        """Get permission grants"""
        pass

    @abstractmethod
    async def set_grant_async(
        self,
        permission_name: str,
        provider_name: str,
        provider_key: str,
        grant_type: PermissionGrantType
    ) -> None:
        """Set permission grant"""
        pass

    @abstractmethod
    async def remove_grant_async(self, permission_name: str, provider_name: str, provider_key: str) -> None:
        """Remove permission grant"""
        pass


class PermissionChecker(IPermissionChecker):
    """Permission checker implementation"""

    def __init__(self, permission_store: IPermissionStore) -> None:
        self.permission_store = permission_store
        self._cache: Dict[str, bool] = {}

    async def is_granted_async(self, permission_name: str, user_id: Optional[str] = None) -> bool:
        """Check if permission is granted"""
        if not user_id:
            return False

        cache_key = f"{user_id}:{permission_name}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Check user permissions
        user_grants = await self.permission_store.get_grants_async("User", user_id)
        for grant in user_grants:
            if self._match_permission(permission_name, grant.permission_name):
                result = grant.grant_type == PermissionGrantType.ALLOW
                self._cache[cache_key] = result
                return result

        # Check role permissions (would need role provider)
        # This is simplified - in real implementation would check user's roles
        role_grants = await self.permission_store.get_grants_async("Role", "*")
        for grant in role_grants:
            if self._match_permission(permission_name, grant.permission_name):
                result = grant.grant_type == PermissionGrantType.ALLOW
                self._cache[cache_key] = result
                return result

        self._cache[cache_key] = False
        return False

    async def is_granted_any_async(self, permission_names: List[str], user_id: Optional[str] = None) -> bool:
        """Check if any permission is granted"""
        for permission_name in permission_names:
            if await self.is_granted_async(permission_name, user_id):
                return True
        return False

    async def is_granted_all_async(self, permission_names: List[str], user_id: Optional[str] = None) -> bool:
        """Check if all permissions are granted"""
        for permission_name in permission_names:
            if not await self.is_granted_async(permission_name, user_id):
                return False
        return True

    def _match_permission(self, permission_name: str, pattern: str) -> bool:
        """Match permission name with pattern (supports wildcards)"""
        return fnmatch.fnmatch(permission_name, pattern)

    def clear_cache(self) -> None:
        """Clear permission cache"""
        self._cache.clear()


class InMemoryPermissionStore(IPermissionStore):
    """In-memory permission store"""

    def __init__(self) -> None:
        self.permissions: Dict[str, Permission] = {}
        self.grants: Dict[str, List[PermissionGrant]] = {}

    async def get_permissions_async(self) -> List[Permission]:
        """Get all permissions"""
        return list(self.permissions.values())

    async def get_permission_async(self, name: str) -> Optional[Permission]:
        """Get permission by name"""
        return self.permissions.get(name)

    async def get_grants_async(self, provider_name: str, provider_key: str) -> List[PermissionGrant]:
        """Get permission grants"""
        key = f"{provider_name}:{provider_key}"
        return self.grants.get(key, [])

    async def set_grant_async(
        self,
        permission_name: str,
        provider_name: str,
        provider_key: str,
        grant_type: PermissionGrantType
    ) -> None:
        """Set permission grant"""
        key = f"{provider_name}:{provider_key}"
        if key not in self.grants:
            self.grants[key] = []

        # Remove existing grant if any
        self.grants[key] = [g for g in self.grants[key] if g.permission_name != permission_name]

        # Add new grant
        self.grants[key].append(PermissionGrant(
            permission_name=permission_name,
            provider_name=provider_name,
            provider_key=provider_key,
            grant_type=grant_type
        ))

    async def remove_grant_async(self, permission_name: str, provider_name: str, provider_key: str) -> None:
        """Remove permission grant"""
        key = f"{provider_name}:{provider_key}"
        if key in self.grants:
            self.grants[key] = [g for g in self.grants[key] if g.permission_name != permission_name]

    def add_permission(self, permission: Permission) -> None:
        """Add permission definition"""
        self.permissions[permission.name] = permission


class AuthorizationService:
    """Authorization service"""

    def __init__(self, permission_checker: IPermissionChecker) -> None:
        self.permission_checker = permission_checker

    async def authorize_async(self, permission: str, user_id: Optional[str] = None) -> None:
        """Authorize permission (raises exception if not granted)"""
        if not await self.permission_checker.is_granted_async(permission, user_id):
            raise PermissionDeniedException(f"Permission '{permission}' is not granted")

    async def authorize_any_async(self, permissions: List[str], user_id: Optional[str] = None) -> None:
        """Authorize any of the permissions"""
        if not await self.permission_checker.is_granted_any_async(permissions, user_id):
            raise PermissionDeniedException(f"None of the permissions {permissions} are granted")

    async def authorize_all_async(self, permissions: List[str], user_id: Optional[str] = None) -> None:
        """Authorize all permissions"""
        if not await self.permission_checker.is_granted_all_async(permissions, user_id):
            raise PermissionDeniedException(f"Not all permissions {permissions} are granted")


class PermissionDeniedException(Exception):
    """Permission denied exception"""
    pass


def require_permission(permission: str) -> Callable:
    """Decorator to require permission"""
    def decorator(func: Callable) -> Callable:
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # This would need to be integrated with the actual auth system
            # to get the current user and check permissions
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_any_permission(*permissions: str) -> Callable:
    """Decorator to require any of the permissions"""
    def decorator(func: Callable) -> Callable:
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # This would need to be integrated with the actual auth system
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_all_permissions(*permissions: str) -> Callable:
    """Decorator to require all permissions"""
    def decorator(func: Callable) -> Callable:
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # This would need to be integrated with the actual auth system
            return await func(*args, **kwargs)
        return wrapper
    return decorator