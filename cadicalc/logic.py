"""Module for the logic of the application."""

from enum import Enum, auto

from cadicalc.patient import RiskData


class Score(Enum):
    """Enumeration of the available scores."""

    BCN_Bio = auto()  # pylint: disable=invalid-name
    SMART = auto()  # pylint: disable=invalid-name
    CHADSVASc = auto()  # pylint: disable=invalid-name

    # pylint: disable
    def bcn_bio(self, data: RiskData) -> "Score": ...  # noqa: D102
    def smart(self, data: RiskData) -> "Score": ...  # noqa: D102
    def chadsvasc(self, data: RiskData) -> "Score": ...  # noqa: D102

    # pylint: enable

    def calculate(self, data: RiskData) -> int:
        """Calculate the score for the given data."""
        match self:
            case Score.BCN_Bio:
                return self.bcn_bio(data)
            case Score.SMART:
                return self.smart(data)
            case Score.CHADSVASc:
                return self.chadsvasc(data)
            case _:
                raise NotImplementedError(f"Score {self} not implemented.")
