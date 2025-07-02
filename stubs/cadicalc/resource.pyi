from typing import Any, Callable, Generic, Self, TypeVar

from _typeshed import Incomplete

CompatibleType = str | int | float | bool
compatibletypes: Incomplete
T = TypeVar("T")

class ResourceManagerError(Exception):
    """Base class for exceptions raised by ResourceManager."""
    def __init__(self, message: str) -> None: ...

class ResourceType:
    """Base class for resources that can be managed by ResourceManager."""

class Resource(Generic[T], ResourceType):
    """Resource type that is loaded immediately."""
    def __init__(self, value: T) -> None: ...
    def value(self) -> T:
        """Return the value of the resource."""

LoaderReturnType = ResourceType | CompatibleType
LoaderFunc = Callable[[], LoaderReturnType]

class LaterType(ResourceType):
    """Resource type that will be lazily loaded when accessed."""
    def __init__(self, loader: LoaderFunc) -> None: ...
    @property
    def value(self) -> LoaderReturnType:
        """Return the value of the resource, loading it if necessary."""

class DeferredType(ResourceType):
    """Resource type that will be loaded in a separate thread."""
    def __init__(self, loader: LoaderFunc) -> None: ...
    @property
    def value(self) -> LoaderReturnType:
        """Return the value of the resource, waiting for loading to complete if necessary."""
    @property
    def is_loaded(self) -> bool:
        """Check if the resource has finished loading."""
    @property
    def is_loading(self) -> bool:
        """Check if the resource is currently being loaded."""
    @classmethod
    def shutdown_thread_pool(cls) -> None:
        """Shutdown the thread pool (should be called on application exit)."""

class ResourceManager:
    """Singleton class for managing resources required by the cadicalc application."""
    def __init__(self) -> None: ...
    @staticmethod
    def instance() -> ResourceManager:
        """Return the singleton instance of the ResourceManager."""
    def add_resource(self, key: str, resource: ResourceType | CompatibleType) -> None:
        """Add a resource to the manager."""
    def add_later(self, key: str, loader: Callable[[], ResourceType | CompatibleType]) -> LaterType:
        """Add a resource that will be lazily loaded when accessed."""
    def add_deferred(
        self, key: str, loader: Callable[[], ResourceType | CompatibleType]
    ) -> DeferredType:
        """Add a resource that will be loaded in a background thread immediately.

        Unlike add_later(), this starts loading the resource immediately in a
        background thread, allowing the main thread to continue without blocking.
        The resource will be available when accessed, either immediately if
        loading is complete, or after waiting for the background thread to finish.

        Args:
            key: The unique identifier for the resource
            loader: A callable that loads and returns the resource

        Returns:
            DeferredType: The deferred resource object
        """
    def get_resource(self, key: str) -> object | None:
        """Retrieve a resource from the manager."""
    def remove_resource(self, key: str) -> None:
        """Remove a resource from the manager."""
    def __getitem__(self, key: str) -> object | None:
        """Override the subscript operator for getting a resource."""
    def __setitem__(self, key: str, resource: ResourceType) -> None:
        """Override the subscript operator for setting a resource."""
    def __enter__(self) -> Self: ...
    def __exit__(self, *exc) -> None: ...
    def shutdown_deferred_loading(self) -> None:
        """Shutdown the thread pool used for deferred loading.

        This should be called when the application is shutting down to ensure
        all background threads are properly terminated.
        """
    def get_deferred_status(self, key: str) -> dict[str, bool] | None:
        """Get the loading status of a deferred resource.

        Args:
            key: The resource key to check

        Returns:
            A dictionary with 'is_loaded' and 'is_loading' status, or None if
            the resource doesn't exist or isn't deferred.
        """

class StringResource(ResourceType):
    """Resource for storing a string value that might be null. For use with ResourceManager."""
    def __init__(self, value: str | None) -> None: ...
    def __eq__(self, other: Any) -> bool: ...
    def __hash__(self) -> int: ...

U = TypeVar("U")

class CallableResource(ResourceType, Generic[T, U]):
    """Resource for storing a callable value. For use with ResourceManager."""
    def __init__(self, value: Callable[..., U]) -> None: ...
    def __call__(self, t: T) -> U:
        """Call the stored function and return the result."""

def later_load_file(filename: str) -> str:
    """Load a file and return the contents."""

def csv_as_list(content: str, delimiter: str = ",") -> list:
    """Split file content by lines and commas (default csv)."""

T = TypeVar("T")
U = TypeVar("U")

class Then(Generic[T, U]):
    """Utility class for chaining functions."""

    value: Incomplete
    def __init__(self, value: Callable[[], T]) -> None: ...
    def then(self, func: Callable[[T], U]) -> Then[U, U]:
        """Chain a function to be called after the current one."""
    def result(self) -> T:
        """Get the final result of the chained functions."""
    def __call__(self) -> T:
        """Call the value function."""
