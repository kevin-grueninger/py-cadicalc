from _typeshed import Incomplete
from cadicalc.patient import RiskData as RiskData
from enum import Enum

class Score(Enum):
    BCN_Bio: Incomplete
    SMART: Incomplete
    CHADSVASc: Incomplete
    def bcn_bio(self, data: RiskData) -> Score: ...
    def smart(self, data: RiskData) -> Score: ...
    def chadsvasc(self, data: RiskData) -> Score: ...
