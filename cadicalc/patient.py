"""Module for the Patient class and associated Data."""

import uuid
from dataclasses import dataclass

from cadicalc.resource import (
    ResourceManager,
    ResourceManagerError,
    ResourceType,
)


@dataclass
class RiskData(ResourceType):
    """Data class for storing risk data."""

    _id: uuid.UUID

    @staticmethod
    def from_dict(data: dict) -> "RiskData":
        """Create a RiskData object from a dictionary of data."""
        raise NotImplementedError  # TODO implement

    @staticmethod
    def load(data: dict) -> ResourceType | ResourceManagerError | Exception:
        """Load the given data into a RiskData object and add it to the resource manager.

        Parameters:
        - data (dict): The data to be loaded into a RiskData object.

        Returns:
        - RiskData | ResourceManagerError: The loaded RiskData object if successful
            , otherwise a ResourceManagerError.

        Raises:
        - ResourceManagerError: If there is an error with the resource manager.
        - Exception: If there is an error loading the data.

        """
        resource_manager: ResourceManager | ResourceManagerError = ResourceManager.instance()
        if isinstance(resource_manager, ResourceManagerError):
            raise resource_manager
        _id = data.get("id")
        if _id is None:
            raise Exception("No id provided.")
        return resource_manager.add_later(_id, lambda: RiskData.from_dict(data))


@dataclass
class Patient:
    """Data class for storing patient data."""

    risk_data: RiskData
    pass
