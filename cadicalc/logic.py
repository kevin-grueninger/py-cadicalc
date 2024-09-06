from cadicalc.patient import RiskData
from enum import Enum, auto



class Score(Enum):
    BCN_Bio = auto()
    SMART = auto()
    CHADSVASc = auto()

    def bcn_bio(self, data: RiskData) -> "Score": ...
    def smart(self, data: RiskData) -> "Score": ...
    def chadsvasc(self, data: RiskData) -> "Score": ...
