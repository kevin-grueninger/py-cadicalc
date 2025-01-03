"""Module for the logic of the application."""

from dataclasses import dataclass
from enum import Enum
from math import exp, gamma, log

from . import medical_data, patient
from .parameters import Parameters


@dataclass
class Score:
    """Score Grading Enum."""

    class Grade(Enum):
        """Score Grade Enum."""

        LOW = 0
        INTERMEDIATE = 1
        HIGH = 2

    score: int | float
    grade: Grade

    def __str__(self) -> str:
        """Return the string representation of the score."""
        return f"{self.score} ({self.grade.name})"


def chf_from_parameters(params: Parameters) -> bool:
    """Analyse the Parameters for Congestive Heart Failure.

    Including the following:
        - Left Ventricular Ejection Fraction (LVEF) < 40%
        - New York Heart Association (NYHA) Class III or IV

        or any positive indication in the Parameter's HeartInsufficiency section.
    """
    hi = params.heart_insufficiency.data
    if hi is None:
        raise ValueError("HeartInsufficiency data is missing")
    if hi.nyha_stage is None:
        raise ValueError("NYHA stage is missing")
    if hi.treatment_in_hospital is None or hi.treatment_in_hospital.data is None:
        raise ValueError("Treatment in hospital is missing")

    return params.lvef < 40 or hi.nyha_stage in [3, 4] or hi.treatment_in_hospital.data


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
    parameters: Parameters = _patient.parameters
    score: int = 0
    # congestive heart failure? (1 point)
    if chf_from_parameters(parameters):
        score += 1
    # hypertension? (1 point)
    if parameters.arterial_hypertension and parameters.arterial_hypertension.data:
        score += 1
    # age >= 75? (1 point)
    if _patient.age() >= 75:
        score += 1
    # diabetes? (1 point)
    if parameters.diabetis_mellitus and parameters.diabetis_mellitus.data:
        score += 1
    # stroke? (2 points)
    if parameters.stroke and parameters.stroke.data:
        score += 2
    # vascular disease? (1 point)
    if parameters.embolic_vascular_occlusion and parameters.embolic_vascular_occlusion.data:
        score += 1
    if 65 >= _patient.age() >= 74:
        score += 1
    if parameters.sex == medical_data.Sex.Female:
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


def bcn_bio(_patient: patient.Patient) -> Score:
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
        E(T) = exp(µ_hat + β_hat' * x) * Γ(1 + σ_hat)

        µ_hat is the estimated intercept obtained from the model
        β_hat' * x is the product of coefficients and patient's characteristics
        Γ(1 + σ_hat) is call the gamma function of the 1 plus the
        estimated "scale" parameter obtained from the model

    """  # noqa: RUF002
    # β: naturallog of HR (hazard ratio)
    # Values according to https://doi.org/10.1371/journal.pone.0085466
    beta_mean_univariate = {
        "age": 1.07,
        "female_gender": 1.07,
        "bmi": 0.96,
        "nyha_stage": 3.25,  # NYHA Ⅲ-Ⅳ
        "lvev": 1.00,  # lvev %
        "lvev_45": 0.98,  # lvev < 45%
        "ischemic_etiology": 1.06,  # ischemic etiology of HF
        "systolic_blood_pressure": 1.00,  # mmhg
        "heart_rate": 1.01,  # bpm
        "diabetis_mellitus": 1.42,
        "atrial_fibrillation": 1.49,
        "hypertension": 1.31,
        "sodium": 0.94,  # mmol/l
        "copd": 1.69,
        "egfr": 0.97,  # ml/min/1.73m²
        "hemoglobin": 0.77,  # g/dl
        "iron_deficiency": 1.42,
        "acei_arb": 0.35,
        "beta_blocker": 0.35,
        "statins": 0.5,
        "loop_diuretics_dose_1": 1.81,
        "loop_diuretics_dose_2": 3.73,
        "spironolactone": 1.03,
        "crt": 0.84,
        "icd": 0.69,
        "cystatin_c": 2.69,  # mg/l
        "hs_ctnt": 11.6,  # ng/l
        "st2": 1.48,  # ng/ml
        "nt_pro_bnp": 1.61,  # pg/ml
    }
    """
    beta_mean_multivariate_wo_marker = {
        "age": 1.04,
        "female_gender": 0.66,
        "bmi": 1.00,
        "nyha_stage": 1.87,  # NYHA Ⅲ-Ⅳ
        "lvev": None,  # lvev %
        "lvev_45": 0.76,  # lvev < 45%
        "ischemic_etiology": 1.22,  # ischemic etiology of HF
        "systolic_blood_pressure": 1.00,  # mmhg
        "heart_rate": 1.00,  # bpm
        "diabetis_mellitus": 1.26,
        "atrial_fibrillation": 1.09,
        "hypertension": 0.97,
        "sodium": 0.94,  # mmol/l
        "copd": 1.11,
        "egfr": 0.99,  # ml/min/1.73m²
        "hemoglobin": 0.9,  # g/dl
        "iron_deficiency": 1.06,
        "acei_arb": 0.69,
        "beta_blocker": 0.58,
        "statins": 0.57,
        "loop_diuretics_dose_1": 1.27,
        "loop_diuretics_dose_2": 1.75,
        "spironolactone": 1.02,
        "crt": 0.92,
        "icd": 1,
        "cystatin_c": None,  # mg/l
        "hs_ctnt": None,  # ng/l
        "st2": None,  # ng/ml
        "nt_pro_bnp": None,  # pg/ml
    }

    beta_mean_multivariate_w_marker = {
        "age": 1.04,
        "female_gender": 0.77,
        "bmi": 1.01,
        "nyha_stage": 1.67,  # NYHA Ⅲ-Ⅳ
        "lvev": None,  # lvev %
        "lvev_45": 0.95,  # lvev < 45%
        "ischemic_etiology": 1.14,  # ischemic etiology of HF
        "systolic_blood_pressure": 1.00,  # mmhg
        "heart_rate": 0.99,  # bpm
        "diabetis_mellitus": 1.2,
        "atrial_fibrillation": 0.96,
        "hypertension": 0.89,
        "sodium": 0.96,  # mmol/l
        "copd": 1.08,
        "egfr": 1,  # ml/min/1.73m²
        "hemoglobin": 0.92,  # g/dl
        "iron_deficiency": 0.98,
        "acei_arb": 0.91,
        "beta_blocker": 0.61,
        "statins": 0.61,
        "loop_diuretics_dose_1": 1.26,
        "loop_diuretics_dose_2": 1.5,
        "spironolactone": 0.89,
        "crt": 0.85,
        "icd": 0.96,
        "cystatin_c": 1.15,  # mg/l
        "hs_ctnt": 3.79,  # ng/l
        "st2": 1.23,  # ng/ml
        "nt_pro_bnp": 1.13,  # pg/ml
    }
    """
    beta_mean_univariate = {k: log(v) for k, v in beta_mean_univariate.items()}
    # beta_mean_multivariate_wo_marker = {k: log(v) for k, v in beta_mean_univariate.items()}
    # beta_mean_multivariate_w_marker = {k: log(v) for k, v in beta_mean_univariate.items()}

    beta = beta_mean_univariate

    # TODO replace with correct µ value
    µ_hat = 0.0  # estimated intercept obtained from the model
    x = _patient.get_beta_values("Univariate", list(beta_mean_univariate.keys()))
    # TODO replace with correct sigma value
    sigma_hat = 0.0  # estimated "scale" parameter obtained from the model

    e_t = exp(µ_hat + _dict_mul(beta, x)) * gamma(1 + sigma_hat)

    match e_t:  # TODO score calculation
        case _:
            return Score(e_t, Score.Grade.HIGH)


def _dict_mul(d1: dict[str, float], d2: dict[str, float]) -> float:
    """Multiply two dictionaries of floats."""
    return sum(d1[k] * d2[k] for k in d1)


def smart(_patient: patient.Patient) -> Score:
    """Calculate the SMART score.

    http://dx.doi.org/10.1136/heartjnl-2013-303640
    """

    parameters = _patient.parameters

    score = age * (-.0850) + age **2 * .00105
        + (parameters.sex == Sex.Male) * 0.156
        + parameters.smoking_status * .262
        + parameters.diabetis_mellitus * .223
        + patient.history of coronary artery disease * .140 
        + history of cerebrovascular disease * .406
        + history of abdominal aortic aneurism * .558
        + history of peripheral arterial disease * .283
        + time since first cv event * .0229
        - hdl cholesterol * .426

    return Score(0, Score.Grade.LOW)  # TODO implement



def smart2(_patient: patient.Patient) -> Score:
    """Calculate the SMART-2 score.

    https://doi.org/10.1093/eurheartj/ehac056
    """
    return Score(0, Score.Grade.LOW)  # TODO implement
