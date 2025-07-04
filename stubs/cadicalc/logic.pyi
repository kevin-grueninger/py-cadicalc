from dataclasses import dataclass
from enum import Enum
from typing import Literal, NamedTuple

from . import patient as patient
from . import resource as resource
from .country import Region as Region
from .patient import Parameters as Parameters
from .patient import Sex as Sex

class SmartReachParams(NamedTuple):
    sex: Sex
    smoking: bool
    diabetes_mellitus: bool
    systolic_bp: int
    cholesterol_total: int
    creatinine: int
    nyha_stage: int
    atrial_fibrillation: bool
    congestive_hf: bool
    geograpgic_region: Region

@dataclass
class Score:
    """Score Grading Enum."""
    class Grade(Enum):
        """Score Grade Enum."""

        LOW = ...
        INTERMEDIATE = ...
        HIGH = ...

    score: int | float
    grade: Grade

def chf_from_parameters(params: Parameters) -> bool:
    """Analyse the Parameters for Congestive Heart Failure.

    Including the following:
        - Left Ventricular Ejection Fraction (LVEF) < 40%
        - New York Heart Association (NYHA) Class III or IV

        or any positive indication in the Parameter's HeartInsufficiency section.
    """

def chads_vasc(params: dict) -> Score:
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
        params: the parameters to calculate the score for
    Returns:
        the calculated score and grade (Score)

    Raises:
        ValueError: if the score is invalid
    """

def bcn_bio(parameters: dict, model: Literal[1, 2, 3, 4, 5, 6, 7, 8]) -> Score:
    """Calculate the BCN-BIO score.

    https://doi.org/10.1371/journal.pone.0085466

    Probability of developing a cardiovascular event at a specific time
        p_hat (T < t | x_i) = 1 - S_hat (t) ^ {exp {β * x_i} - (β * x_bar)}

        p_hat (T < t | x_i) probability yo develop the event at time "T" before time "t"
        giving a combination "x_i" of patient characteristics
        S_hat(t) = estimated survival at time "t"
        (β * x_i_bar) = the vector of β coefficients
        (β * x) = the vector of β coefficients multiplied by the vector of mean covariances

    Life expectancy Term
        E(T) = exp(µ_hat + β_hat\' * x) * Γ(1 + σ_hat)

        µ_hat is the estimated intercept obtained from the model
        β_hat\' * x is the product of coefficients and patient\'s characteristics
        Γ(1 + σ_hat) is call the gamma function of the 1 plus the
        estimated "scale" parameter obtained from the model
    """

def cardiovascular_model(
    sex: Sex,
    smoking: bool,
    diabetes_mellitus: bool,
    systolic_bp: int,
    cholesterol_total: int,
    creatinine: int,
    nyha_stage: int,
    atrial_fibrillation: bool,
    congestive_hf: bool,
    geograpgic_region: Region,
): ...
def non_cardiovascular_model(
    sex: Sex,
    smoking: bool,
    age: int,
    diabetes_mellitus: bool,
    systolic_bp: int,
    cholesterol_total: int,
    creatinine: int,
    nyha_stage: int,
    atrial_fibrillation: bool,
    congestive_hf: bool,
    geograpgic_region: Region,
): ...
def smart(params: dict) -> Score:
    """Calculate the SMART score.

    http://dx.doi.org/10.1136/heartjnl-2013-303640
    """

def smart2(_patient: patient.Patient) -> Score:
    """Calculate the SMART-2 score.

    https://doi.org/10.1093/eurheartj/ehac056
    """
