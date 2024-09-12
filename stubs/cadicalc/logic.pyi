from _typeshed import Incomplete
from cadicalc.patient import RiskData as RiskData
from enum import Enum

class Score(Enum):
    """Enumeration of the available scores."""
    BCN_Bio: Incomplete
    SMART: Incomplete
    CHADSVASc: Incomplete
    def bcn_bio(self, data: RiskData) -> Score: ...
    def smart(self, data: RiskData) -> Score: ...
    def chadsvasc(self, data: RiskData) -> Score: ...
    def calculate(self, data: RiskData) -> int:
        """Calculate the score for the given data."""
