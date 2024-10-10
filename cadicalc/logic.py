"""Module for the logic of the application."""

from dataclasses import dataclass
from enum import Enum

import cadicalc.patient as patient


@dataclass
class Score:
    """Score Grading Enum."""

    class Grade(Enum):
        """Score Grade Enum."""

        LOW = 0
        INTERMEDIATE = 1
        HIGH = 2

    score: int
    grade: Grade

    def __str__(self) -> str:
        """Return the string representation of the score."""
        return f"{self.score} ({self.grade.name})"


def chf_from_parameters(hi: patient.HeartInsufficiency) -> bool:
    """Analyse the Parameters for Congestive Heart Failure.

    Including the following:
        - Left Ventricular Ejection Fraction (LVEF) < 40%
        - New York Heart Association (NYHA) Class III or IV

        or any positive indication in the Parameter's HeartInsufficiency section.
    """
    return hi.lvef < 40 or hi.nyha in [3, 4] or hi.treatment_in_hospital


def chads_vasc(_patient: patient.Patient) -> Score:  # noqa: C901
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
    parameters: patient.Parameters = _patient.parameters
    score: int = 0
    # congestive heart failure? (1 point)
    if chf_from_parameters(parameters.heart_insufficiency):  # heart failure
        score += 1
    # hypertension? (1 point)
    if parameters.arterial_hypertension:
        score += 1
    # age >= 75? (1 point)
    if _patient.age() >= 75:
        score += 1
    # diabetes? (1 point)
    if parameters.diabetis_mellitus:
        score += 1
    # stroke? (2 points)
    if parameters.stroke:
        score += 2
    # vascular disease? (1 point)
    if parameters.embolic_vascular_occlusion:
        score += 1
    if 65 >= _patient.age() >= 74:
        score += 1
    if parameters.sex == patient.Sex.Female:
        score += 1

    match score:
        case 0:
            return Score(score, Score.Grade.LOW)
        case 1:
            return Score(score, Score.Grade.INTERMEDIATE)
        case 2, 3, 4, 5:
            return Score(score, Score.Grade.HIGH)
        case _:
            return Score(score, Score.Grade.HIGH)
