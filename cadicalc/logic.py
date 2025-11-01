"""Module for the logic of the application."""

import logging
import math
from dataclasses import dataclass
from enum import Enum
from typing import Literal, NamedTuple, Optional

from . import patient, resource
from .country import Region
from .patient import Parameters, Sex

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
    hi = params.heart_insufficiency
    if hi is None:
        raise ValueError("HeartInsufficiency data is missing")
    if hi.nyha_stage is None:
        raise ValueError("NYHA stage is missing")
    if hi.treatment_in_hospital is None:
        raise ValueError("Treatment in hospital is missing")

    return params.lvef < 40 or hi.nyha_stage in [3, 4] or hi.treatment_in_hospital


def chads_vasc(params: dict) -> Score:
    """Calculate the CHA₂DS₂-VASc score.

    chest 2010; 137(2):263-272 https://doi.org/10.1378/chest.09-1584

    The score is calculated as follows:

        congestive heart failure? (1 point)
        hypertension? (1 point)
        age >= 75? (2 point)
        diabetes mellitus? (1 point)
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
    score: int = 0
    # congestive heart failure? (1 point)
    if params["congestive_heart_failure"]:
        score += 1
    # hypertension? (1 point)
    if params["arterial_hypertension"]:
        score += 1
    # age >= 75? (1 point)
    if params["age"] >= 75:
        score += 1
    # diabetes? (1 point)
    if params["diabetes_mellitus"]:
        score += 1
    # stroke? (2 points)
    if params["stroke"]:
        score += 2
    # vascular disease? (1 point)
    if params["vascular_disease"]:
        score += 1
    if 65 <= params["age"] < 75:
        score += 1
    if params["sex"] == Sex.Female:
        score += 1

    match score:
        case 0:
            return Score(score, Score.Grade.LOW)
        case 1:
            return Score(score, Score.Grade.INTERMEDIATE)
        case _ if 2 <= score <= 9:
            return Score(score, Score.Grade.HIGH)
        case _:
            raise ValueError("Invalid score")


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

# TODO: fill _smart_parameter_limits with the correct values
_smart_parameter_limits = {}


def _bcn_beta() -> dict:
    # return the bcn beta coefficients by model index

    # ensure loader is registered so each call loads fresh data
    rm = resource.ResourceManager.instance()
    rm.add_later(
        "resources/data/bcn_beta_coeffs",
        resource.Then(lambda: "resources/data/bcn_beta_coeffs.csv")
        .then(resource.later_load_file)
        .then(resource.csv_as_list),
    )
    coeffs: list = rm.get_resource(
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


def _preprocess_bcn_parameters(params: dict) -> dict:
    """Preprocess BCN Bio parameters according to V2 requirements.
    
    Applies transformations and renames keys to match CSV column names:
    - NYHA: converts I/II -> 0, III/IV -> 1
    - LVEF: converts to binary (>=45% -> 1, <45% -> 0)
    - Furosemide: converts dose to 3 binary categories
    - NT-proBNP: log transformation
    - hs-cTnT: log transformation and squared log
    - ST2: divide by 10 and squared
    - HF duration: already log-transformed, rename to match CSV
    - Diabetes: rename to match CSV
    """
    processed = params.copy()
    
    # NYHA binary conversion (I/II = 0, III/IV = 1)
    if "nyha" in processed and processed["nyha"] is not None:
        processed["nyha"] = 1 if processed["nyha"] >= 3 else 0
    
    # LVEF binary conversion (>=45% = 1, <45% = 0)
    if "lvef" in processed and processed["lvef"] is not None:
        processed["ejection fraction"] = 1 if processed["lvef"] >= 45 else 0
    
    # Furosemide dose categories (need to handle in preprocessing)
    # This is handled by the CSV having separate columns for dose_1, dose_2, dose_3
    
    # NT-proBNP log transformation
    if "ntprobnp" in processed and processed["ntprobnp"] is not None and processed["ntprobnp"] > 0:
        processed["log ntprobnp"] = math.log(processed["ntprobnp"])
    
    # hs-cTnT log transformation and squared
    if "hs-ctnt" in processed and processed["hs-ctnt"] is not None and processed["hs-ctnt"] > 0:
        log_hstnt = math.log(processed["hs-ctnt"])
        processed["log hsctnt"] = log_hstnt
        processed["sqr log hsctnt"] = log_hstnt ** 2
    
    # ST2 divided by 10 and squared
    if "st2" in processed and processed["st2"] is not None and processed["st2"] > 0:
        st2_div_10 = processed["st2"] / 10
        processed["st2 div 10"] = st2_div_10
        processed["sqr st2 div 10"] = st2_div_10 ** 2
    
    # HF duration: rename to match CSV (already log-transformed in _bcn_bio_params)
    if "hf duration" in processed:
        processed["log hf duration"] = processed["hf duration"]
    
    # Diabetes: rename to match CSV
    if "diabetes" in processed:
        processed["diabetes mellitus"] = processed["diabetes"]
    
    # sglt2i: add default value if missing (not in original R code, but in CSV)
    if "sglt2i" not in processed:
        processed["sglt2i"] = 0  # Default to not on SGLT2 inhibitor
    
    return processed


def _rename_keys(bcn_beta: dict) -> dict:
    """Map CSV column names to parameter names used in calculations."""
    mapping = [
        ("ejection fraction", "lvef"),
        ("statins", "statin treatment"),
        ("furosemide dose 1", "furosemide/torasemide"),
        ("furosemide dose 2", "furosemide_dose_2"),
        ("furosemide dose 3", "furosemide_dose_3"),
        ("betablocker", "beta blocker treatment"),
        ("hospitalization prev year", "no. hospitalizations"),
        ("acei/arb", "acei_arb"),
        # These are not renamed - they're kept as-is to match preprocessed param names
        # ("log hf duration", "hf duration"),  # Already transformed, keep original name
        # ("diabetes mellitus", "diabetes"),  # Keep simple name
        # sglt2i stays as-is
    ]
    for old, new in mapping:
        if old in bcn_beta and new is not None:
            bcn_beta[new] = bcn_beta.pop(old)
        elif old in bcn_beta:
            bcn_beta.pop(old)
    return bcn_beta


def _select_bio_parameters(beta_coeffs: dict, model: Literal[1, 2, 3, 4, 5, 6, 7, 8]) -> dict:
    """Select the coefficients required for the specific model.
    
    Returns only the coefficients that are non-zero for the given model,
    effectively filtering out parameters not used in that model.
    """
    # Filter out special keys that aren't parameters
    return {
        k: v for k, v in beta_coeffs.items()
        if k not in ["intercept", "gamma"] and v != 0
    }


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

    # clamp all values to acceptable ranges (only for parameters that exist)
    for k in _bcn_bio_parameter_limits:
        if k in params and params[k] is not None:
            params[k] = _bcn_clamp_range(params[k], k)

    # convert the 'hf duration' to log(hf duration)
    if "hf duration" in params and params["hf duration"] is not None:
        params["hf duration"] = math.log(params["hf duration"])

    return params


def bcn_bio(
    parameters: dict, 
    model: Literal[1, 2, 3, 4, 5, 6, 7, 8],
    target_year: Literal[1, 2, 3] = 1
) -> Score:
    """Calculate the BCN-BIO score Version 2 (2018).

    Reference V2: https://doi.org/10.1002/ejhf.949
    Reference V1: https://doi.org/10.1371/journal.pone.0085466

    Calculates mortality risk for heart failure patients.

    Mortality probability formula:
        mortality_risk = 1 - surv_estimate^exp(vector_multiplications - sum_product)

    Where:
        surv_estimate = baseline survival probability for target year
            - 1-year: 0.94255165
            - 2-year: 0.873441862  
            - 3-year: 0.797519459
        sum_product = intercept from coefficients (model-specific)
        vector_multiplications = sum of (parameter * coefficient) for all parameters

    Args:
        parameters: Patient parameters dictionary
        model: Model number (1-8) based on available biomarkers
            - Model 1: Clinical only
            - Model 2: Clinical + NT-proBNP
            - Model 3: Clinical + hs-cTnT
            - Model 4: Clinical + ST2
            - Model 5: Clinical + NT-proBNP + ST2
            - Model 6: Clinical + NT-proBNP + hs-cTnT
            - Model 7: Clinical + hs-cTnT + ST2
            - Model 8: Clinical + all biomarkers
        target_year: Target timeframe for mortality prediction (1, 2, or 3 years)

    Returns:
        Score with mortality risk as percentage
    """
    params = _bcn_bio_params(parameters)
    if not params:
        raise ValueError("BCN Bio parameters validation failed")

    # Preprocess parameters (NYHA conversion, LVEF binary, log transforms, etc.)
    params = _preprocess_bcn_parameters(params)

    # Get model-specific beta coefficients
    beta_coeffs = _bcn_beta()[model - 1]
    sum_product = beta_coeffs["intercept"]  # This is the intercept/sum_product from R code
    
    # Set surv_estimate based on target year (from R implementation)
    # These are time-specific, not model-specific
    if target_year == 1:
        surv_estimate = 0.94255165
    elif target_year == 2:
        surv_estimate = 0.873441862
    elif target_year == 3:
        surv_estimate = 0.797519459
    else:
        raise ValueError(f"Invalid target_year: {target_year}. Must be 1, 2, or 3.")

    # Rename keys to match parameter names
    beta_coeffs = _rename_keys(beta_coeffs)

    # Select only the coefficients used in this model (non-zero coefficients)
    beta_coeffs = _select_bio_parameters(beta_coeffs, model)

    # Calculate vector_multiplications: sum(parameter * coefficient)
    # This matches the R code's vector_product() approach
    # Only multiply for keys that exist in both dicts
    vector_multiplications = sum(
        beta_coeffs[k] * params[k]
        for k in beta_coeffs
        if k in params and params[k] is not None
    )

    # Calculate mortality risk using exact formula from R implementation
    # Formula: mortality_score = 1 - surv_estimate^exp(vector_multiplications - sum_product)
    exponent = math.exp(vector_multiplications - sum_product)
    mortality_risk = 1 - (surv_estimate ** exponent)

    # Convert to percentage and grade
    mortality_percent = mortality_risk * 100

    # Risk stratification thresholds (as per BCN Bio documentation)
    if mortality_percent < 10:
        grade = Score.Grade.LOW
    elif mortality_percent < 25:
        grade = Score.Grade.INTERMEDIATE
    else:
        grade = Score.Grade.HIGH

    return Score(mortality_percent, grade)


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
