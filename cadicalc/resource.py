"""Resource management module.

Provides access to the singleton class `ResourceManager`
to manages all resources required by the cadicalc appliaction.
"""

import logging
from typing import Any, Callable, Generic, Self, TypeVar

import ujson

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


LoaderReturnType = ResourceType | CompatibleType
LoaderFunc = Callable[[], LoaderReturnType]


class LaterType(ResourceType):
    """Resource type that will be lazily loaded when accessed."""

    def __init__(self, loader: LoaderFunc) -> None:
        self._loader = loader
        self._value: LoaderReturnType | None = None

    @property
    def value(self) -> LoaderReturnType:
        """Return the value of the resource, loading it if necessary."""
        if self._value is None:
            self._value = self._loader()
        return self._value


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

    def add_later(
        self, key: str, loader: Callable[[], ResourceType | CompatibleType]
    ) -> LaterType:
        """Add a resource that will be lazily loaded when accessed."""
        logging.debug("Adding lazy resource: `%s`", key)
        lazy_resource = LaterType(loader)
        self._resources[key] = lazy_resource
        return lazy_resource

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


def _later_load_file(filename: str) -> str:
    """Load a file and return the contents."""
    with open(filename, encoding="utf-8") as file:
        return file.read()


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


# add the resources lazily to the resource manager
with ResourceManager() as manager:
    import cadicalc.gui.gui as gui

    manager.add_later("gui/main", lambda: gui.ComponentKey.MAIN.value)
    manager.add_later("gui/topbar", lambda: gui.ComponentKey.TOPBAR.value)
    manager.add_later("gui/file", lambda: gui.ComponentKey.FILE.value)
    manager.add_later("gui/table", lambda: gui.ComponentKey.TABLE.value)

    manager.add_later(
        "data/text/display",
        Then(lambda: "resources/data/display.json")
        .then(_later_load_file)
        .then(ujson.loads),
    )
