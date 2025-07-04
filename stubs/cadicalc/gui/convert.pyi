from datetime import date
from enum import Enum
from typing import Any, TypeVar

from ..patient import (
    BloodPressure as BloodPressure,
)
from ..patient import (
    Cholesterol as Cholesterol,
)
from ..patient import (
    Diuretics as Diuretics,
)
from ..patient import (
    EmbolicVascularOcclusion as EmbolicVascularOcclusion,
)
from ..patient import (
    HeartInsufficiency as HeartInsufficiency,
)
from ..patient import (
    Statins as Statins,
)
from ..util import Drug as Drug

T = TypeVar("T")
PrimitiveType = str | bool | int | float
DomainType = (
    Drug
    | BloodPressure
    | Cholesterol
    | Statins
    | Diuretics
    | EmbolicVascularOcclusion
    | HeartInsufficiency
    | date
    | Enum
)
ConvertedType = PrimitiveType | dict[str, Any] | list[Any] | DomainType | None
QMLDataType = dict[str, Any] | PrimitiveType | None

def dict_to_data(data: QMLDataType, expected_type: type[T] | None = None) -> ConvertedType:
    """Convert a dictionary from QML to the appropriate Python data type.

    Expects QML data in the unified format:
    - Primitives: {"value": X, "qt_type": "int|double|string|bool"}
    - Complex objects: {"qt_type": "BloodPressure|Cholesterol|...", "dict": {...}}
    - Lists: {"value": [...], "qt_type": "list|dict_list"}

    Args:
        data: The data received from QML in unified format
        expected_type: The expected Python type (optional)

    Returns:
        The converted Python value
    """

class DictToData:
    """Utility class to convert dictionaries from QML to Python data types."""
    @staticmethod
    def handle_primitive(data: QMLDataType) -> PrimitiveType | None:
        """Handle primitive data types."""
    @staticmethod
    def handle_none(data: QMLDataType) -> QMLDataType | None:
        """Handle None values."""
    @staticmethod
    def handle_value_types(data: dict[str, Any], qt_type: str | None) -> PrimitiveType | None:
        """Handle simple value types."""
    @staticmethod
    def handle_enum(data: dict[str, Any], expected_type: type | None) -> int | str | Enum | None:
        """Handle enum types."""
    @staticmethod
    def handle_date(data: dict[str, Any]) -> date | None:
        """Handle date type."""
    @staticmethod
    def handle_dict(data: dict[str, Any], expected_type: str | type | None) -> dict[str, Any]:
        """Convert a dictionary to a Python data type."""
    @staticmethod
    def handle_drug(data: dict[str, Any]) -> Drug:
        """Convert a dictionary to a Drug object."""
    @staticmethod
    def handle_diuretics(data: dict[str, Any]) -> Diuretics:
        """Convert a dictionary to a Diuretics object."""
    @staticmethod
    def handle_cholesterol(data: dict[str, Any]) -> Cholesterol:
        """Convert a dictionary to a Cholesterol object."""
    @staticmethod
    def handle_statins(data: dict[str, Any]) -> Statins:
        """Convert a dictionary to a dictionary of statins."""
    @staticmethod
    def handle_blood_pressure(data: dict[str, Any]) -> BloodPressure:
        """Convert a dictionary to a BloodPressure object."""
    @staticmethod
    def handle_embolic_vascular_occlusion(data: dict[str, Any]) -> EmbolicVascularOcclusion:
        """Convert a dictionary to an EmbolicVascularOcclusion object."""
    @staticmethod
    def handle_heart_insufficiency(data: dict[str, Any]) -> HeartInsufficiency:
        """Convert a dictionary to a HeartInsufficiency object."""
