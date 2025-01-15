"""Module for the logic of the application."""

import logging
import math
from dataclasses import dataclass
from enum import Enum
from typing import Literal, NamedTuple, Optional

from . import patient, resource
from .country import Region
from .medical_data import Sex
from .parameters import Parameters

SmartReachParams = NamedTuple(
    "SmartReachParams",
    [
        (
            "sex",
            Sex,
        ),
        (
            "smoking",
            bool,
        ),
        ("diabetes_mellitus", bool),
        ("systolic_bp", int),  # ?? TODO, only systolic bp??
        (
            "cholesterol_total",
            int,
        ),
        ("creatinine", int),
        ("nyha_stage", int),
        (
            "atrial_fibrillation",
            bool,
        ),
        (
            "congestive_hf",
            bool,
        ),
        ("geograpgic_region", Region),
    ],
)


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
    if parameters.sex == Sex.Female:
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


_bcn_bio_parameter_limits = {
    "age": (35, 88, 70.3),
    "lvef": (10, 71, 34),
    "sodium": (130, 147, 139),
    "egfr": (6.4, 109.7, 51.2),
    "hemoglobin": (8.8, 17.1, 12.9),
    "ntprobnp": (21.8017, 34800.59, 1361.5),
    "hs-ctnt": (3, 265.45, 22.6),
    "st2": (18.089, 157.074, 38.1),
    "hf duration": (0.5, 246.948, 27),
    "no. hospitalizations": (0, 8, 0),
}

with resource.ResourceManager.instance() as rm:
    rm.add_later(
        "resources/data/hazard_ratios",
        resource.Then(lambda: "resources/data/hazard_ratios.csv")
        .then(resource.later_load_file)
        .then(resource.csv_as_list),
    )
    rm.add_later(
        "resources/data/bcn_beta_coeffs",
        resource.Then(lambda: "resources/data/bcn_beta_coeffs.csv")
        .then(resource.later_load_file)
        .then(resource.csv_as_list),
    )


def _bcn_beta() -> dict:
    # return the bcn beta coefficients by model index

    coeffs: list = resource.ResourceManager.instance().get_resource(
        "resources/data/bcn_beta_coeffs",
    )  # type: ignore

    # beta by keys instead of as list
    coeff_by_model_index = {x: {} for x in range(len(coeffs[0]) - 1)}
    # create dict {model_index: {key: value_for_key_at_index}}
    for row in coeffs:
        key = row[0]
        for i, value in enumerate(row[1:], start=0):
            coeff_by_model_index[i][key] = float(value)

    # Todo: check values
    return coeff_by_model_index  # type: ignore


def _rename_keys(bcn_beta: dict) -> dict:
    """Some keys need to be renamed from the loaded medical data."""
    mapping = [
        ("ejection fraction", "lvef"),
        ("statins", "statin treatment"),
        # TODO how should we correctly handle the furosemide doses?
        ("furosemide dose 1", "furosemide/torasemide"),
        ("furosemide dose 2", None),
        ("furosemide dose 3", None),
        ("betablocker", "beta blocker treatment"),
        ("log hf duration", "hf duration"),
        ("hospitalization prev year", "no. hospitalizations"),
        ("log ntprobnp", "ntprobnp"),
        ("log hsctnt", "hs-ctnt"),
        ("st2 div 10", "st2"),
    ]
    for old, new in mapping:
        if new is not None and old in bcn_beta:
            bcn_beta[new] = bcn_beta.pop(old)
        else:
            if old in bcn_beta:
                del bcn_beta[old]
    return bcn_beta


def _select_bio_parameters(params: dict, model: Literal[1, 2, 3, 4, 5, 6, 7, 8]) -> dict:
    """Select the parameters required for the specific model."""
    _model1 = [
        "age",
        "female",
        "nyha",
        "lvef",
        "furosemide/torasemide",
        "statin treatment",
        "sodium",
        "egfr",
        "hemoglobin",
        "acei/arb",
        "beta blocker treatment",
        "hf duration",
        "diabetes mellitus",
        "no. hospitalizations",
        "mra",
        "icd",
        "crt",
        "arni",
        "sglt2i",
        "hf duration",
    ]
    match model:
        case 1:
            return {k: params[k] for k in _model1}
        case 2:
            return {k: params[k] for k in [*_model1, "ntprobnp"]}
        case 3:
            return {k: params[k] for k in [*_model1, "hs-ctnt"]}
        case 4:
            return {k: params[k] for k in [*_model1, "st2"]}
        case 5:
            return {k: params[k] for k in [*_model1, "ntprobnp", "st2"]}
        case 6:
            return {k: params[k] for k in [*_model1, "ntprobnp", "hs-ctnt"]}
        case 7:
            return {k: params[k] for k in [*_model1, "hs-ctnt", "st2"]}
        case 8:
            return {k: params[k] for k in [*_model1, "ntprobnp", "hs-ctnt", "st2"]}


def _bcn_median(key: str) -> float | int:
    return _bcn_bio_parameter_limits[key][2]


def _bcn_clamp_range(val: float | int, key: str) -> float | int:
    limits: tuple = _bcn_bio_parameter_limits[key]
    if val < limits[0]:
        return limits[0]
    if val > limits[1]:
        return limits[1]
    return val


def _bcn_bio_params(params: dict) -> Optional[dict]:
    """Check and set the required fields to calculate the parameters for the bcn bio score."""
    # if any of the mandatory fields are missing return None
    for k in [
        "age",
        "female",
        "nyha",
        # "no. hf hospitalizations",
    ]:
        if k not in params or params[k] is None:
            logging.debug("BCN Bio failed, because `%s` was not set", k)
            return None

    # we deviate from the paper for now
    # because we dont list the number of hospitalizations
    # -> Fall back to the median value
    # TODO check wether actual datasets will list this
    params["no. hospitalizations"] = _bcn_median("no. hospitalizations")

    for k in ["lvef", "sodium", "hemoglobin", "egfr", "hf duration"]:
        if params[k] is None:
            params[k] = _bcn_median(k)

    # if there is still values missing in the parameters replace them with the median
    for k in params:
        if params[k] is None and k in _bcn_bio_parameter_limits:
            logging.debug("Replacing missing value for `%s` with median", k)
            params[k] = _bcn_median(k)

    # clamp all values to acceptable ranges
    for k in _bcn_bio_parameter_limits:
        params[k] = _bcn_clamp_range(params[k], k)

    # convert the 'hf duration' to log(hf duration)
    params["hf duration"] = math.log(params["hf duration"])

    return params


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
        E(T) = exp(µ_hat + β_hat' * x) * Γ(1 + σ_hat)

        µ_hat is the estimated intercept obtained from the model
        β_hat' * x is the product of coefficients and patient's characteristics
        Γ(1 + σ_hat) is call the gamma function of the 1 plus the
        estimated "scale" parameter obtained from the model
    """
    params = _bcn_bio_params(parameters)
    if not params:
        raise ValueError("")

    beta_coeffs = _bcn_beta()[model - 1]
    intercept = beta_coeffs["intercept"]
    gamma = beta_coeffs["gamma"]
    # rename the keys to match the parameter names
    beta_coeffs = _rename_keys(beta_coeffs)
    # select the beta coefficients for the model
    beta_coeffs = _select_bio_parameters(beta_coeffs, model)

    bx = _dict_mul(beta_coeffs, params)
    E_T = math.exp(intercept + bx) * gamma

    # TODO specific class for bcn score
    return Score(E_T, Score.Grade.LOW)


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
):
    # for smart reach score
    return (
        (sex == Sex.Male) * 0.072
        + smoking * 0.4309
        + diabetes_mellitus * 0.4357
        - systolic_bp * 0.0281
        + systolic_bp**2 * 0.0001
        - cholesterol_total * 0.3671
        + cholesterol_total**2 * 0.0356
        + creatinine * 0.0061
        + (nyha_stage == 2) * 0.3176
        + (nyha_stage == 3) * 0.2896
        + atrial_fibrillation * 0.2143
        + congestive_hf * 0.4447
        - (geograpgic_region == Region.Netherlands) * 0.1232
        + (geograpgic_region == Region.United_States_of_America) * 0.1552
    )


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
):
    # for smart reach score
    return (
        (sex == Sex.Male) * 0.5986
        + smoking * (4.2538 - age * 0.0486)
        + diabetes_mellitus * 0.4065
        - systolic_bp * 0.0074
        - cholesterol_total * 0.003
        - creatinine * 0.0189
        + 0.0001
        + creatinine**2 * 0.0001
        + (nyha_stage == 2) * 0.1442
        + (nyha_stage == 3) * 0.5694
        + atrial_fibrillation * 0.3212
        + congestive_hf * 0.2061
        - (geograpgic_region == Region.Netherlands) * 0.1232
        + (geograpgic_region == Region.United_States_of_America) * 0.4134
    )


def _dict_vec_mul(d1: dict[str, float], d2: dict[str, float]) -> dict[str, float]:
    """Multiply each dictionary entry of d1 with d2"""
    for k in d1:
        assert k in d2
    return {k: d1[k] * d2[k] for k in d1}


def _dict_mul(d1: dict[str, float], d2: dict[str, float]) -> float:
    """Multiply two dictionaries of floats."""
    return sum(d1[k] * d2[k] for k in d1)


def smart(params: dict) -> Score:
    """Calculate the SMART score.

    http://dx.doi.org/10.1136/heartjnl-2013-303640
    """
    age = params["age"]
    male = params["male"]
    smoking = params["smoking"]
    diabetes_mellitus = params["diabetes mellitus"]
    systolic_bp = params["systolic bp"]
    coronary_heart_disease = params["coronary heart disease"]
    cerebrovascular_disease = params["cerebrovascular disease"]
    peripheral_arterial_disease = params["peripheral arterial disease"]
    abdominal_aortic_aneurism = params["abdominal aortic aneurysm"]
    hf_duration = params["hf duration"]
    hdl_cholesterol = params["hdl cholesterol"]
    total_cholesterol = params["total cholesterol"]
    egfr = params["egfr"]
    hs_crp = params["hs-crp"]
    antithrombotic = params["antithrombotic"]

    if hs_crp == 0:
        raise ValueError("hs-crp must not be 0")

    A: float = (
        age * (-0.0850)
        + age**2 * 0.00105
        + male * 0.156
        + smoking * 0.262
        + systolic_bp * 0.00429
        + diabetes_mellitus * 0.223
        + coronary_heart_disease * 0.140
        + cerebrovascular_disease * 0.406
        + abdominal_aortic_aneurism * 0.558
        + peripheral_arterial_disease * 0.283
        + hf_duration * 0.0229
        - hdl_cholesterol * 0.426
        + total_cholesterol * 0.0959
        - egfr * 0.0532
        + egfr**2 * 0.000306
        + math.log(hs_crp) * 0.139
    )

    # TODO CVD? PAD?
    score: float = max(
        1 - 0.81066 ** math.exp(A + 2.099),
        1 - 0.7184 ** math.exp(A + 1.933),  # CVD
        1 - 0.70594 ** math.exp(A + 1.4),  # PAD
    )

    if not antithrombotic:
        score = 1 - (1 - score) ** (1 / 0.81)

    return Score(score * 100, Score.Grade.LOW)


def smart2(_patient: patient.Patient) -> Score:
    """Calculate the SMART-2 score.

    https://doi.org/10.1093/eurheartj/ehac056
    """
    return Score(0, Score.Grade.LOW)  # TODO implement
