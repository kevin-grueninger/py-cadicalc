"""Resource management module.

Provides access to the singleton class `ResourceManager`
to manages all resources required by the cadicalc appliaction.
"""

import logging
import threading
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Any, Callable, Generic, Self, TypeVar

CompatibleType = str | int | float | bool
compatibletypes = (str, int, float, bool)

T = TypeVar("T")


class ResourceManagerError(Exception):
    """Base class for exceptions raised by ResourceManager."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class ResourceType:
    """Base class for resources that can be managed by ResourceManager."""


class Resource(Generic[T], ResourceType):
    """Resource type that is loaded immediately."""

    def __init__(self, value: T) -> None:
        self._value = value

    def value(self) -> T:
        """Return the value of the resource."""
        return self._value





class LaterType(ResourceType, Generic[T]):
    """Resource type that will be lazily loaded when accessed."""

    def __init__(self, loader:  Callable[[], T]) -> None:
        self._loader = loader
        self._value: T | None = None

    @property
    def value(self) -> T | None:
        """Return the value of the resource, loading it if necessary."""
        if self._value is None:
            # unpack resource if needed
            loaded = self._loader()
            if isinstance(loaded, Resource):
                self._value = loaded.value()
            else:
                self._value = loaded
        return self._value


class DeferredType(ResourceType, Generic[T]):
    """Resource type that will be loaded in a separate thread."""

    _thread_pool: ThreadPoolExecutor | None = None
    _thread_pool_lock = threading.Lock()

    def __init__(self, loader:  Callable[[], T]) -> None:
        self._loader = loader
        self._future: Future[T] | None = None
        self._value: T | None = None
        self._error: Exception | None = None
        self._start_loading()

    @classmethod
    def _get_thread_pool(cls) -> ThreadPoolExecutor:
        """Get or create the shared thread pool for deferred loading."""
        if cls._thread_pool is None:
            with cls._thread_pool_lock:
                if cls._thread_pool is None:
                    cls._thread_pool = ThreadPoolExecutor(
                        max_workers=4, thread_name_prefix="resource_loader"
                    )
                    logging.debug("Created thread pool for deferred resource loading")
        return cls._thread_pool

    def _start_loading(self) -> None:
        """Start loading the resource in a background thread."""

        def load_with_error_handling() -> T:
            try:
                result = self._loader()
                logging.debug("Deferred resource loaded successfully")
                return result
            except Exception as e:
                logging.error("Error loading deferred resource: %s", e)
                self._error = e
                raise

        thread_pool = self._get_thread_pool()
        self._future = thread_pool.submit(load_with_error_handling)
        logging.debug("Started deferred loading of resource")

    @property
    def value(self) -> T:
        """Return the value of the resource, waiting for loading to complete if necessary."""
        if self._value is not None:
            return self._value

        if self._error is not None:
            raise self._error

        if self._future is not None:
            try:
                self._value = self._future.result()
                logging.debug("Deferred resource loading completed")
                return self._value
            except Exception as e:
                self._error = e
                raise

        # Fallback: load synchronously if no future was created
        logging.warning("Deferred loading failed, falling back to synchronous loading")
        self._value = self._loader()
        return self._value

    @property
    def is_loaded(self) -> bool:
        """Check if the resource has finished loading."""
        return self._value is not None or self._error is not None

    @property
    def is_loading(self) -> bool:
        """Check if the resource is currently being loaded."""
        return self._future is not None and not self._future.done()

    @classmethod
    def shutdown_thread_pool(cls) -> None:
        """Shutdown the thread pool (should be called on application exit)."""
        if cls._thread_pool is not None:
            with cls._thread_pool_lock:
                if cls._thread_pool is not None:
                    cls._thread_pool.shutdown(wait=True)
                    cls._thread_pool = None
                    logging.debug("Shutdown thread pool for deferred resource loading")


class ResourceManager:
    """Singleton class for managing resources required by the cadicalc application."""

    _instance: Self | None = None

    def __init__(self) -> None:
        if ResourceManager._instance is not None:
            raise ResourceManagerError("This class is a singleton!")
        else:
            """Initialize a new instance of the ResourceManager."""
            self._resources: dict[str, ResourceType] = {}
            ResourceManager._instance = self
            logging.info("ResourceManager initialized.")

    @staticmethod
    def instance() -> "ResourceManager":
        """Return the singleton instance of the ResourceManager."""
        if ResourceManager._instance is None:
            ResourceManager._instance = ResourceManager()  # type: ignore
        return ResourceManager._instance  # type: ignore

    # !NOTICE false positive, since we fill a dict that will accept any
    def add_resource(self, key: str, resource: ResourceType | CompatibleType) -> None:
        """Add a resource to the manager."""
        logging.debug("Adding resource: `%s`", key)
        if isinstance(resource, compatibletypes):
            if isinstance(resource, str):
                self._resources[key] = StringResource(resource)
            else:
                self._resources[key] = Resource(resource)
        else:
            self._resources[key] = resource

    def add_later(self, key: str, loader: Callable[[], ResourceType | CompatibleType]) -> LaterType:
        """Add a resource that will be lazily loaded when accessed."""
        logging.debug("Adding lazy resource: `%s`", key)
        lazy_resource = LaterType(loader)
        self._resources[key] = lazy_resource
        return lazy_resource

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
        logging.debug("Adding deferred resource: `%s`", key)
        deferred_resource = DeferredType(loader)
        self._resources[key] = deferred_resource
        return deferred_resource

    def get_resource(self, key: str) -> object | None:
        """Retrieve a resource from the manager."""
        logging.debug("Getting resource: `%s`", key)
        if key not in self._resources:
            return None
        resource = self._resources.get(key)
        if isinstance(resource, LaterType):
            value = Resource(resource.value)
            self._resources[key] = value
            return value.value()
        if isinstance(resource, DeferredType):
            # For deferred resources, get the value (which may block if still loading)
            value = Resource(resource.value)
            self._resources[key] = value
            return value.value()
        if isinstance(resource, Resource):
            return resource.value()
        return resource

    def remove_resource(self, key: str) -> None:
        """Remove a resource from the manager."""
        if key in self._resources:
            del self._resources[key]

    def __getitem__(self, key: str) -> object | None:
        """Override the subscript operator for getting a resource."""
        return self.get_resource(key)

    def __setitem__(self, key: str, resource: ResourceType) -> None:
        """Override the subscript operator for setting a resource."""
        self.add_resource(key, resource)

    def __enter__(self) -> Self:
        return self  # type: ignore

    def __exit__(self, *exc) -> None:  # noqa: ANN002 # TODO ADD TYPE HINTS
        pass

    def shutdown_deferred_loading(self) -> None:
        """Shutdown the thread pool used for deferred loading.

        This should be called when the application is shutting down to ensure
        all background threads are properly terminated.
        """
        DeferredType.shutdown_thread_pool()
        logging.info("Deferred loading thread pool shutdown")

    def get_deferred_status(self, key: str) -> dict[str, bool] | None:
        """Get the loading status of a deferred resource.

        Args:
            key: The resource key to check

        Returns:
            A dictionary with 'is_loaded' and 'is_loading' status, or None if
            the resource doesn't exist or isn't deferred.
        """
        if key not in self._resources:
            return None
        resource = self._resources.get(key)
        if isinstance(resource, DeferredType):
            return {
                "is_loaded": resource.is_loaded,
                "is_loading": resource.is_loading,
            }
        return None


class StringResource(ResourceType):
    """Resource for storing a string value that might be null. For use with ResourceManager."""

    def __init__(self, value: str | None) -> None:
        self._value = value

    def __str__(self) -> str:
        if self._value is None:
            raise ValueError("No value set for this resource.")
        return self._value

    def __repr__(self) -> str:
        return self.__str__()

    def __eq__(self, other: Any) -> bool:  # noqa: ANN401
        if isinstance(other, StringResource):
            return self._value == other._value
        if isinstance(other, str):
            return self._value == other
        return False

    def __hash__(self) -> int:
        return hash(self._value)


U = TypeVar("U")


class CallableResource(ResourceType, Generic[T, U]):
    """Resource for storing a callable value. For use with ResourceManager."""

    def __init__(self, value: Callable[..., U]) -> None:
        self._value = value

    def __call__(self, t: T) -> U:
        """Call the stored function and return the result."""
        return self._value(t)


### Add static resources here ###


def later_load_file(filename: str) -> str:
    """Load a file and return the contents."""
    with open(filename, encoding="utf-8") as file:
        return file.read()


def csv_as_list(content: str, delimiter: str = ",") -> list:
    """Split file content by lines and commas (default csv)."""
    return [line.split(delimiter) for line in content.replace("\r", "").split("\n")]


T = TypeVar("T")
U = TypeVar("U")


class Then(Generic[T, U]):
    """Utility class for chaining functions."""

    def __init__(self, value: Callable[[], T]) -> None:
        self.value = value

    def then(self, func: Callable[[T], U]) -> "Then[U, U]":
        """Chain a function to be called after the current one."""
        return Then(lambda: func(self.value()))

    def result(self) -> T:
        """Get the final result of the chained functions."""
        return self.value()

    def __call__(self) -> T:
        """Call the value function."""
        return self.result()
