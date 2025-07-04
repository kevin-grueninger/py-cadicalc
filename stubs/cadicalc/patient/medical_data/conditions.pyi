from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any

import tomlkit.items

from ... import util as util

@dataclass
class HeartInsufficiency(util.AsDict):
    """Heart Insufficiency details."""
    class NyhaStage(Enum):
        """NYHA Stage of Heart Insufficiency."""

        StageI = ...
        StageII = ...
        StageIII = ...
        StageIV = ...

    first_diagnosis: date
    treatment_in_hospital: bool | None
    nyha_stage: NyhaStage
    def as_toml(self) -> tomlkit.items.Table:
        """Return the heart insufficiency as a string for toml serialization."""
    @staticmethod
    def from_toml(table: dict[str, Any]) -> HeartInsufficiency:
        """Convert a dict of toml data to HeartInsufficiency."""
    def as_value_list(self) -> list[str]:
        """Return the heart insufficiency as a list of values."""

@dataclass
class EmbolicVascularOcclusion(util.AsDict):
    """Embolic Vascular Occlusion details."""

    peripheral: bool | None
    cerebro_vascular: bool | None
    def __bool__(self) -> bool:
        """Return true if the patient has an embolic vascular occlusion."""
    def as_toml(self) -> tomlkit.items.Table:
        """Return the embolic vascular occlusion as a string for toml serialization."""
    @staticmethod
    def from_toml(table: dict[str, Any] | str | None) -> EmbolicVascularOcclusion:
        """Convert a dict of toml data to EmbolicVascularOcclusion.

        Args:
            table: The value to convert to EmbolicVascularOcclusion. Can be a dictionary
                  with peripheral and cerebro_vascular keys, a string, or None.

        Returns:
            An EmbolicVascularOcclusion instance
        """
    def as_value_list(self) -> list[str]:
        """Return the embolic vascular occlusion as a list of values."""
