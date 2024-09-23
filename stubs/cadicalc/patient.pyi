from cadicalc.resource import ResourceManager as ResourceManager, ResourceManagerError as ResourceManagerError, ResourceType as ResourceType
from dataclasses import dataclass

@dataclass
class RiskData(ResourceType):
    """Data class for storing risk data."""
    @staticmethod
    def from_dict(data: dict) -> RiskData:
        """Create a RiskData object from a dictionary of data."""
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

@dataclass
class Patient:
    """Data class for storing patient data."""
    risk_data: RiskData
