import uuid
from dataclasses import dataclass

from cadicalc.resource import (
    ResourceManager,
    ResourceManagerError,
    ResourceType,
)


@dataclass
class RiskData(ResourceType):
    _id: uuid.UUID

    def from_dict(data: dict) -> "RiskData":
        raise NotImplementedError  # TODO implement

    @staticmethod
    def load(data: dict) -> "RiskData" | ResourceManagerError | Exception:
        """
        Load the given data into a RiskData object and add it to the resource manager.

        Parameters:
        - data (dict): The data to be loaded into a RiskData object.

        Returns:
        - RiskData | ResourceManagerError: The loaded RiskData object if successful
            , otherwise a ResourceManagerError.

        Raises:
        - ResourceManagerError: If there is an error with the resource manager.
        - Exception: If there is an error loading the data.

        """
        resource_manager: ResourceManager | ResourceManagerError = (
            ResourceManager.instance()
        )
        if isinstance(resource_manager, ResourceManagerError):
            raise resource_manager
        _id = data.get("id")
        if _id is None:
            raise Exception("No id provided.")
        return resource_manager.add_later(_id, lambda: RiskData.from_dict(data))


@dataclass
class Patient:
    risk_data: RiskData
    pass