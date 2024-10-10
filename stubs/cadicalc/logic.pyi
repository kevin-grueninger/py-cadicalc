import cadicalc.patient as patient
from dataclasses import dataclass
from enum import Enum

@dataclass
class Score:
    """Score Grading Enum."""
    class Grade(Enum):
        """Score Grade Enum."""
        LOW = ...
        INTERMEDIATE = ...
        HIGH = ...
    score: int
    grade: Grade

def chf_from_parameters(hi: patient.HeartInsufficiency) -> bool:
    """Analyse the Parameters for Congestive Heart Failure.

    Including the following:
        - Left Ventricular Ejection Fraction (LVEF) < 40%
        - New York Heart Association (NYHA) Class III or IV

        or any positive indication in the Parameter's HeartInsufficiency section.
    """
def chads_vasc(_patient: patient.Patient) -> Score:
    """Calculate the CHA₂DS₂-VASc score.

    chest 2010; 137(2):263-272 https://doi.org/10.1378/chest.09-1584

    The score is calculated as follows:

        congestive heart failure? (1 point)
        hypertension? (1 point)
        age >= 75? (2 point)
        diabetis mellitus? (1 point)
        stroke, transient ischemic attack (tia) or thromboemolism history? (2 points)
        vascular disease? (1 point)
        age 65-74? (1 point)
        Sex category (female)? (1 point)

    A score of 0: Low risk.
    A score of 1: Intermediate risk.
    A score of 2-5: High risk.

    Parameters:
        patient: the patient to calculate the score for
    Returns:
        the calculated score and grade (Score)
    """
