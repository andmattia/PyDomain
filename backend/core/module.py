from abc import ABC, abstractmethod
from typing import Type, Dict, List, Optional, Any
from dataclasses import dataclass, field
import importlib
import logging

logger = logging.getLogger(__name__)


@dataclass
class ModuleInfo:
    """Module metadata"""
    name: str
    version: str
    dependencies: List[str] = field(default_factory=list)
    is_loaded: bool = False


class ModuleManager:
    """Manages module lifecycle and dependencies"""

    def __init__(self) -> None:
        self._modules: Dict[str, 'Module'] = {}
        self._module_info: Dict[str, ModuleInfo] = {}
        self._initialized_modules: List[str] = []

    def register_module(self, module_class: Type['Module']) -> None:
        """Register a module class"""
        module = module_class()
        module_name = module.get_name()

        if module_name in self._modules:
            raise ValueError(f"Module {module_name} is already registered")

        self._modules[module_name] = module
        self._module_info[module_name] = ModuleInfo(
            name=module_name,
            version=module.get_version(),
            dependencies=module.get_dependencies()
        )

    def initialize_modules(self) -> None:
        """Initialize all modules respecting dependencies"""
        for module_name in self._resolve_dependencies():
            if module_name not in self._initialized_modules:
                module = self._modules[module_name]
                module.pre_configure()
                module.configure()
                module.post_configure()
                self._initialized_modules.append(module_name)
                self._module_info[module_name].is_loaded = True
                logger.info(f"Module {module_name} initialized")

    def _resolve_dependencies(self) -> List[str]:
        """Resolve module dependencies using topological sort"""
        visited = set()
        result = []

        def visit(name: str) -> None:
            if name in visited:
                return
            visited.add(name)

            if name in self._module_info:
                for dep in self._module_info[name].dependencies:
                    if dep in self._modules:
                        visit(dep)
                result.append(name)

        for module_name in self._modules:
            visit(module_name)

        return result

    def get_module(self, name: str) -> Optional['Module']:
        """Get a module by name"""
        return self._modules.get(name)

    def shutdown(self) -> None:
        """Shutdown all modules"""
        for module_name in reversed(self._initialized_modules):
            module = self._modules[module_name]
            module.shutdown()
            logger.info(f"Module {module_name} shutdown")


class Module(ABC):
    """Base class for all modules"""

    @abstractmethod
    def get_name(self) -> str:
        """Get module name"""
        pass

    @abstractmethod
    def get_version(self) -> str:
        """Get module version"""
        pass

    def get_dependencies(self) -> List[str]:
        """Get module dependencies"""
        return []

    def pre_configure(self) -> None:
        """Called before configure"""
        pass

    @abstractmethod
    def configure(self) -> None:
        """Configure the module"""
        pass

    def post_configure(self) -> None:
        """Called after configure"""
        pass

    def shutdown(self) -> None:
        """Cleanup when module is shutdown"""
        pass


class DependsOn:
    """Decorator to specify module dependencies"""

    def __init__(self, *dependencies: Type[Module]):
        self.dependencies = dependencies

    def __call__(self, cls: Type[Module]) -> Type[Module]:
        original_get_dependencies = cls.get_dependencies

        def new_get_dependencies(self: Module) -> List[str]:
            deps = original_get_dependencies(self)
            for dep_class in self.dependencies:
                dep_instance = dep_class()
                deps.append(dep_instance.get_name())
            return deps

        cls.get_dependencies = new_get_dependencies
        return cls