from typing import Any, Type, Dict, Optional, Callable
from dependency_injector import containers, providers
import inspect
from functools import wraps


class ServiceCollection:
    """Service collection for dependency injection"""

    def __init__(self) -> None:
        self.container = containers.DynamicContainer()
        self._service_mapping: Dict[Type, providers.Provider] = {}

    def add_singleton(self, service_type: Type, implementation: Optional[Type] = None) -> None:
        """Add a singleton service"""
        impl = implementation or service_type
        provider = providers.Singleton(impl)
        self._register_service(service_type, provider)

    def add_transient(self, service_type: Type, implementation: Optional[Type] = None) -> None:
        """Add a transient service"""
        impl = implementation or service_type
        provider = providers.Factory(impl)
        self._register_service(service_type, provider)

    def add_scoped(self, service_type: Type, implementation: Optional[Type] = None) -> None:
        """Add a scoped service"""
        impl = implementation or service_type
        provider = providers.ThreadSafeSingleton(impl)
        self._register_service(service_type, provider)

    def add_instance(self, service_type: Type, instance: Any) -> None:
        """Add an existing instance as a service"""
        provider = providers.Object(instance)
        self._register_service(service_type, provider)

    def _register_service(self, service_type: Type, provider: providers.Provider) -> None:
        """Register a service with its provider"""
        service_name = service_type.__name__
        setattr(self.container, service_name, provider)
        self._service_mapping[service_type] = provider

    def build_provider(self) -> 'ServiceProvider':
        """Build the service provider"""
        return ServiceProvider(self.container, self._service_mapping)


class ServiceProvider:
    """Service provider for resolving dependencies"""

    def __init__(self, container: containers.DynamicContainer,
                 service_mapping: Dict[Type, providers.Provider]) -> None:
        self.container = container
        self._service_mapping = service_mapping

    def get_service(self, service_type: Type) -> Optional[Any]:
        """Get a service by type"""
        provider = self._service_mapping.get(service_type)
        if provider:
            return provider()
        return None

    def get_required_service(self, service_type: Type) -> Any:
        """Get a required service by type"""
        service = self.get_service(service_type)
        if service is None:
            raise ValueError(f"Service {service_type.__name__} not found")
        return service

    def create_scope(self) -> 'ServiceScope':
        """Create a new service scope"""
        return ServiceScope(self)


class ServiceScope:
    """Scoped service provider"""

    def __init__(self, provider: ServiceProvider) -> None:
        self.provider = provider
        self._scoped_instances: Dict[Type, Any] = {}

    def get_service(self, service_type: Type) -> Optional[Any]:
        """Get a scoped service"""
        if service_type in self._scoped_instances:
            return self._scoped_instances[service_type]

        service = self.provider.get_service(service_type)
        if service:
            self._scoped_instances[service_type] = service
        return service

    def __enter__(self) -> 'ServiceScope':
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self._scoped_instances.clear()


def inject(func: Callable) -> Callable:
    """Decorator for dependency injection"""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        sig = inspect.signature(func)
        bound = sig.bind_partial(*args, **kwargs)

        for param_name, param in sig.parameters.items():
            if param_name not in bound.arguments and param.annotation != param.empty:
                service = get_global_provider().get_service(param.annotation)
                if service:
                    bound.arguments[param_name] = service

        return func(*bound.args, **bound.kwargs)

    return wrapper


_global_provider: Optional[ServiceProvider] = None


def set_global_provider(provider: ServiceProvider) -> None:
    """Set the global service provider"""
    global _global_provider
    _global_provider = provider


def get_global_provider() -> ServiceProvider:
    """Get the global service provider"""
    if _global_provider is None:
        raise RuntimeError("Global service provider not configured")
    return _global_provider