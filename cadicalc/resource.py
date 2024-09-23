"""Resource management module.

Provides access to the singleton class `ResourceManager`
to manages all resources required by the cadicalc appliaction.
"""

import logging
from typing import Any, Callable, Self


class ResourceManagerError(Exception):
    """Base class for exceptions raised by ResourceManager."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class ResourceType:
    """Base class for resources that can be managed by ResourceManager."""


class Resource(ResourceType):
    """Resource type that is loaded immediately."""

    def __init__(self, value) -> None:  # noqa: ANN001
        self._value = value


class LaterType(ResourceType):
    """Resource type that will be lazily loaded when accessed."""

    def __init__(self, loader: Callable[[], ResourceType]) -> None:
        self._loader = loader
        self._value: ResourceType | None = None

    @property
    def value(self) -> ResourceType:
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
            self._resources = {}
            ResourceManager._instance = self
            logging.info("ResourceManager initialized.")

    @staticmethod
    def instance() -> "ResourceManager":
        """Return the singleton instance of the ResourceManager."""
        if ResourceManager._instance is None:
            ResourceManager._instance = ResourceManager()  # type: ignore
        return ResourceManager._instance  # type: ignore

    # !NOTICE false positive, since we fill a dict that will accept any
    def add_resource(self, key: str, resource: Any) -> None:  # noqa: ANN401
        """Add a resource to the manager."""
        self._resources[key] = resource

    def add_later(self, key: str, loader: Callable[[], ResourceType]) -> LaterType:
        """Add a resource that will be lazily loaded when accessed."""
        logging.debug(f"Adding lazy resource: `{key}`")
        lazy_resource = LaterType(loader)
        self._resources[key] = lazy_resource
        return lazy_resource

    def get_resource(self, key: str) -> Any:  # noqa: ANN401
        """Retrieve a resource from the manager."""
        logging.debug(f"Getting resource: `{key}`")
        if key not in self._resources:
            return None
        resource = self._resources.get(key)
        if isinstance(resource, LaterType):
            return resource.value
        return resource

    def remove_resource(self, key: str) -> None:
        """Remove a resource from the manager."""
        if key in self._resources:
            del self._resources[key]

    def __getitem__(self, key: str) -> ResourceType | None:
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
        return self._value or ValueError("No value set for this resource.")

    def __repr__(self) -> str:
        return self.__str__()


### Add static resources here ###

import cadicalc.gui.gui as gui  # noqa: E402

# add the resources lazily to the resource manager
ResourceManager().instance().add_resource("gui/main", gui.ComponentKey.MAIN.value)
ResourceManager().instance().add_resource("gui/topbar", gui.ComponentKey.TOPBAR.value)
ResourceManager().instance().add_resource("gui/file", gui.ComponentKey.FILE.value)
ResourceManager().instance().add_resource("gui/table", gui.ComponentKey.TABLE.value)
