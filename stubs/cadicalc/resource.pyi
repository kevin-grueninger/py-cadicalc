from typing import Any, Callable, Self

class ResourceManagerError(Exception):
    """Base class for exceptions raised by ResourceManager."""
    def __init__(self, message: str) -> None: ...

class ResourceType:
    """Base class for resources that can be managed by ResourceManager."""

class Resource(ResourceType):
    """Resource type that is loaded immediately."""
    def __init__(self, value) -> None: ...

class LaterType(ResourceType):
    """Resource type that will be lazily loaded when accessed."""
    def __init__(self, loader: Callable[[], ResourceType]) -> None: ...
    @property
    def value(self) -> ResourceType:
        """Return the value of the resource, loading it if necessary."""

class ResourceManager:
    """Singleton class for managing resources required by the cadicalc application."""
    def __init__(self) -> None: ...
    @staticmethod
    def instance() -> ResourceManager:
        """Return the singleton instance of the ResourceManager."""
    def add_resource(self, key: str, resource: Any) -> None:
        """Add a resource to the manager."""
    def add_later(self, key: str, loader: Callable[[], ResourceType]) -> LaterType:
        """Add a resource that will be lazily loaded when accessed."""
    def get_resource(self, key: str) -> Any:
        """Retrieve a resource from the manager."""
    def remove_resource(self, key: str) -> None:
        """Remove a resource from the manager."""
    def __getitem__(self, key: str) -> ResourceType | None:
        """Override the subscript operator for getting a resource."""
    def __setitem__(self, key: str, resource: ResourceType) -> None:
        """Override the subscript operator for setting a resource."""
    def __enter__(self) -> Self: ...
    def __exit__(self, *exc) -> None: ...

class StringResource(ResourceType):
    """Resource for storing a string value that might be null. For use with ResourceManager."""
    def __init__(self, value: str | None) -> None: ...
