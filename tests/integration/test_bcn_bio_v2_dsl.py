"""Test BCN BIO v2 Python implementation against R reference implementation.

This module tests the BCN BIO HF v2 score Python implementation against the
reference R implementation from the dieterich-lab/HiGHmedUCCScores repository.

Reference:
- R Package: https://github.com/dieterich-lab/HiGHmedUCCScores
- Function: calc_bcn_biohf_v2() in R/ucc_bcn_biohf_score_v2.R
- Paper: Lupón et al. (2018) - DOI: 10.1002/ejhf.949
- Web Calculator: http://ww2.bcnbiohfcalculator.org/web/calculations
"""

import math
import random
import unittest
from typing import TypedDict

from cadicalc.logic import bcn_bio


class BCNBioV2Parameters(TypedDict):
    """Type definition for BCN BIO v2 parameters matching R implementation."""

    age: int
    gender_f: int  # 0=male, 1=female
    nyha: int  # 1-4 (will be converted to binary: I/II=0, III/IV=1)
    lv_ef: int  # Left ventricular ejection fraction (%)
    sodium: int  # mmol/L
    egfr: float  # ml/min/1.73m²
    hb: float  # Hemoglobin g/dL
    furosemide2: int  # Furosemide >40 mg/day: 0=no, 1=yes
    statin: int  # 0=no, 1=yes
    acei_arb: int  # 0=no, 1=yes
    betablock: int  # 0=no, 1=yes
    # V2 specific parameters
    hf_duration: int  # Heart failure duration in months
    diabetes: int  # 0=no, 1=yes
    prev_admission: int  # Previous HF hospitalization in last year: 0=no, 1=yes
    mra: int  # Mineralocorticoid receptor antagonist: 0=no, 1=yes
    icd: int  # Implantable cardioverter-defibrillator: 0=no, 1=yes
    crt: int  # Cardiac resynchronization therapy: 0=no, 1=yes
    arni: int  # ARNI treatment: 0=no, 1=yes
    # Optional biomarkers (0 if not available)
    ntprobnp: float  # pg/mL
    hstnt: float  # ng/L (high-sensitivity cardiac Troponin T)
    st2: float  # ng/mL


def generate_bcn_bio_v2_parameters() -> BCNBioV2Parameters:
    """Generate random BCN BIO v2 parameters within valid ranges.

    Ranges based on R implementation's d_minmaxmedianV2 table:
    - age: 35-88 years (median: 70.3)
    - lv_ef: 10-71% (median: 34)
    - sodium: 130-147 mmol/L (median: 139)
    - egfr: 6.4-109.7 ml/min/1.73m² (median: 51.2)
    - hb: 8.8-17.1 g/dL (median: 12.9)
    - ntprobnp: 21.8-34800.59 pg/mL (median: 1361.5)
    - hstnt: 3-265.45 ng/L (median: 22.6)
    - st2: 18.089-157.074 ng/mL (median: 38.1)
    - hf_duration: 0.5-246.948 months (median: 27)
    """
    return BCNBioV2Parameters(
        age=random.randint(35, 88),
        gender_f=random.randint(0, 1),
        nyha=random.randint(1, 4),
        lv_ef=random.randint(10, 71),
        sodium=random.randint(130, 147),
        egfr=round(random.uniform(6.4, 109.7), 1),
        hb=round(random.uniform(8.8, 17.1), 1),
        furosemide2=random.randint(0, 1),
        statin=random.randint(0, 1),
        acei_arb=random.randint(0, 1),
        betablock=random.randint(0, 1),
        hf_duration=random.randint(1, 246),
        diabetes=random.randint(0, 1),
        prev_admission=random.randint(0, 1),
        mra=random.randint(0, 1),
        icd=random.randint(0, 1),
        crt=random.randint(0, 1),
        arni=random.randint(0, 1),
        ntprobnp=round(random.uniform(21.8, 34800.59), 2) if random.random() > 0.5 else 0.0,
        hstnt=round(random.uniform(3, 265.45), 2) if random.random() > 0.5 else 0.0,
        st2=round(random.uniform(18.089, 157.074), 3) if random.random() > 0.5 else 0.0,
    )


def calc_bcn_bio_v2_reference(
    params: BCNBioV2Parameters, target_param: str = "1_year_mort", selected_model: str = "model1"
) -> float:
    """Calculate BCN BIO v2 score using reference R implementation logic.

    This is a Python translation of calc_bcn_biohf_v2() from:
    https://github.com/dieterich-lab/HiGHmedUCCScores/blob/main/R/ucc_bcn_biohf_score_v2.R

    Args:
        params: Patient parameters
        target_param: "1_year_mort", "2_year_mort", or "3_year_mort"
        selected_model: Model name (e.g., "model1" for clinical only)

    Returns:
        Mortality probability (0-1)
    """
    # Set baseline survival estimates (from R code lines 268-270)
    if target_param == "1_year_mort":
        surv_estimate = 0.94255165
    elif target_param == "2_year_mort":
        surv_estimate = 0.873441862
    elif target_param == "3_year_mort":
        surv_estimate = 0.797519459
    else:
        raise ValueError(f"Invalid target_param: {target_param}")

    # Beta coefficients for Model 1 (Clinical only) - from supplementary material
    # These are the actual coefficients used in the BCN Bio-HF V2 calculator
    # Source: https://onlinelibrary.wiley.com/doi/full/10.1002/ejhf.949
    beta_coeffs = {
        "age": 0.0216806,
        "gender_f": 0.3217541,
        "nyha": 0.5515222,
        "lv_ef": -0.6057101,
        "sodium": -0.0328032,
        "egfr": -0.0094880,
        "hb": -0.1290773,
        "furosemide1": 0.0,  # Not used in our test (dose 0-40mg)
        "furosemide2": 0.3640228,  # Dose >40mg
        "statin": -0.2639846,
        "acei_arb": -0.2748860,
        "betablock": -0.4458443,
        # V2 specific coefficients
        "log_hf_duration": 0.1549270,
        "diabetes": 0.2199726,
        "prev_admission": 0.5367517,
        "mra": -0.0971658,
        "icd": -0.3214700,
        "crt": -0.2779412,
        "arni": -0.5395324,
    }

    # Intercept/sum_product for model1 (from R code)
    sum_product = -2.06210515390792

    # Parameter preprocessing (from R code lines 304-315)
    # NYHA conversion: I/II → 0, III/IV → 1
    nyha_processed = 1 if params["nyha"] >= 3 else 0

    # LVEF conversion: ≥45% → 1, <45% → 0
    lvef_processed = 1 if params["lv_ef"] >= 45 else 0

    # Log transformation for HF duration (if > 0)
    log_hf_duration = math.log(params["hf_duration"]) if params["hf_duration"] > 0 else 0

    # Calculate vector multiplications (from R code lines 348-370)
    # This is the sum of (parameter * coefficient) for all parameters
    vector_multiplications = (
        params["age"] * beta_coeffs["age"]
        + params["gender_f"] * beta_coeffs["gender_f"]
        + nyha_processed * beta_coeffs["nyha"]
        + lvef_processed * beta_coeffs["lv_ef"]
        + params["sodium"] * beta_coeffs["sodium"]
        + params["egfr"] * beta_coeffs["egfr"]
        + params["hb"] * beta_coeffs["hb"]
        + params["furosemide2"] * beta_coeffs["furosemide2"]
        + params["statin"] * beta_coeffs["statin"]
        + params["acei_arb"] * beta_coeffs["acei_arb"]
        + params["betablock"] * beta_coeffs["betablock"]
        + log_hf_duration * beta_coeffs["log_hf_duration"]
        + params["diabetes"] * beta_coeffs["diabetes"]
        + params["prev_admission"] * beta_coeffs["prev_admission"]
        + params["mra"] * beta_coeffs["mra"]
        + params["icd"] * beta_coeffs["icd"]
        + params["crt"] * beta_coeffs["crt"]
        + params["arni"] * beta_coeffs["arni"]
    )

    # Calculate mortality score (from R code line 373)
    # Formula: mortality_score = 1 - surv_estimate^exp(vector_multiplications - sum_product)
    mortality_score = 1 - surv_estimate ** math.exp(vector_multiplications - sum_product)

    return mortality_score


class TestBCNBioV2Python(unittest.TestCase):
    """Test BCN BIO v2 Python implementation against R reference.

    Note: BCN BIO v2 score uses the Python implementation (cadicalc.logic.bcn_bio)
    because the calculation requires complex beta coefficients from CSV files.
    The DSL file (bcn_bio_v2_rules.txt) contains only validation and metadata.
    """

    def test_clinical_only_model_vs_reference(self):
        """Test clinical-only model (no biomarkers) against R reference.

        Uses Model 1 from the R implementation which includes only clinical
        parameters without biomarkers (NT-proBNP, hs-cTnT, ST2).
        """
        # Fixed test case from R documentation example
        params = BCNBioV2Parameters(
            age=68,
            gender_f=0,  # Male
            nyha=3,  # NYHA III
            lv_ef=30,
            sodium=130,
            egfr=45.0,
            hb=12.0,
            furosemide2=1,  # >40 mg/day
            statin=1,
            acei_arb=1,
            betablock=1,
            hf_duration=10,
            diabetes=0,
            prev_admission=1,
            mra=0,
            icd=1,
            crt=0,
            arni=0,
            ntprobnp=0.0,  # No biomarkers
            hstnt=0.0,
            st2=0.0,
        )

        # Calculate reference value
        ref_mortality = calc_bcn_bio_v2_reference(params, "1_year_mort", "model1")
        ref_percent = ref_mortality * 100

        # Calculate Python implementation value
        python_params = {
            "age": params["age"],
            "female": params["gender_f"] == 1,
            "nyha": params["nyha"],
            "lvef": params["lv_ef"],
            "sodium": params["sodium"],
            "egfr": params["egfr"],
            "hb": params["hb"],
            "furosemide/torasemide": params["furosemide2"] == 1,
            "statin treatment": params["statin"] == 1,
            "acei/arb": params["acei_arb"] == 1,
            "betablocker": params["betablock"] == 1,
            "hf duration": params["hf_duration"],
            "diabetes": params["diabetes"] == 1,
            "prev_admission": params["prev_admission"] == 1,
            "mra": params["mra"] == 1,
            "icd": params["icd"] == 1,
            "crt": params["crt"] == 1,
            "arni": params["arni"] == 1,
            "ntprobnp": params["ntprobnp"],
            "hs-ctnt": params["hstnt"],
            "st2": params["st2"],
        }

        python_score = bcn_bio(python_params, model=1, target_year=1)
        python_percent = python_score.score

        # Compare with 2 decimal places tolerance (0.01% absolute difference)
        self.assertAlmostEqual(
            python_percent,
            ref_percent,
            places=2,
            msg=f"Python: {python_percent:.4f}%, Reference: {ref_percent:.4f}%",
        )

    def test_nyha_preprocessing(self):
        """Test NYHA class preprocessing (I/II → 0, III/IV → 1)."""
        base_params = BCNBioV2Parameters(
            age=68,
            gender_f=0,
            nyha=2,
            lv_ef=45,
            sodium=139,
            egfr=50.0,
            hb=13.0,
            furosemide2=0,
            statin=1,
            acei_arb=1,
            betablock=1,
            hf_duration=24,
            diabetes=0,
            prev_admission=0,
            mra=0,
            icd=0,
            crt=0,
            arni=0,
            ntprobnp=0.0,
            hstnt=0.0,
            st2=0.0,
        )

        # Test NYHA II (should map to 0)
        params_low = base_params.copy()
        params_low["nyha"] = 2
        ref_low = calc_bcn_bio_v2_reference(params_low)

        # Test NYHA III (should map to 1)
        params_high = base_params.copy()
        params_high["nyha"] = 3
        ref_high = calc_bcn_bio_v2_reference(params_high)

        # NYHA III should have higher mortality than NYHA II
        self.assertGreater(ref_high, ref_low, "NYHA III should have higher mortality than NYHA II")

    def test_lvef_preprocessing(self):
        """Test LVEF preprocessing (≥45% → 1, <45% → 0)."""
        base_params = BCNBioV2Parameters(
            age=68,
            gender_f=0,
            nyha=2,
            lv_ef=30,
            sodium=139,
            egfr=50.0,
            hb=13.0,
            furosemide2=0,
            statin=1,
            acei_arb=1,
            betablock=1,
            hf_duration=24,
            diabetes=0,
            prev_admission=0,
            mra=0,
            icd=0,
            crt=0,
            arni=0,
            ntprobnp=0.0,
            hstnt=0.0,
            st2=0.0,
        )

        # Test LVEF < 45% (should map to 0)
        params_low = base_params.copy()
        params_low["lv_ef"] = 30
        ref_low = calc_bcn_bio_v2_reference(params_low)

        # Test LVEF ≥ 45% (should map to 1)
        params_high = base_params.copy()
        params_high["lv_ef"] = 50
        ref_high = calc_bcn_bio_v2_reference(params_high)

        # Higher LVEF should have lower mortality
        self.assertLess(ref_high, ref_low, "Higher LVEF should have lower mortality")

    def test_medication_effects(self):
        """Test medication effects on mortality risk."""
        base_params = BCNBioV2Parameters(
            age=68,
            gender_f=0,
            nyha=3,
            lv_ef=30,
            sodium=139,
            egfr=50.0,
            hb=13.0,
            furosemide2=1,
            statin=0,
            acei_arb=0,
            betablock=0,
            hf_duration=24,
            diabetes=0,
            prev_admission=0,
            mra=0,
            icd=0,
            crt=0,
            arni=0,
            ntprobnp=0.0,
            hstnt=0.0,
            st2=0.0,
        )

        # Test without medications
        ref_no_meds = calc_bcn_bio_v2_reference(base_params)

        # Test with all guideline-directed medical therapy (GDMT)
        params_with_meds = base_params.copy()
        params_with_meds["statin"] = 1
        params_with_meds["acei_arb"] = 1
        params_with_meds["betablock"] = 1
        ref_with_meds = calc_bcn_bio_v2_reference(params_with_meds)

        # GDMT should reduce mortality
        self.assertLess(
            ref_with_meds, ref_no_meds, "Guideline-directed medical therapy should reduce mortality"
        )

    def test_device_therapy_effects(self):
        """Test ICD and CRT effects on mortality risk."""
        base_params = BCNBioV2Parameters(
            age=68,
            gender_f=0,
            nyha=3,
            lv_ef=25,
            sodium=139,
            egfr=50.0,
            hb=13.0,
            furosemide2=1,
            statin=1,
            acei_arb=1,
            betablock=1,
            hf_duration=24,
            diabetes=0,
            prev_admission=0,
            mra=0,
            icd=0,
            crt=0,
            arni=0,
            ntprobnp=0.0,
            hstnt=0.0,
            st2=0.0,
        )

        # Test without devices
        ref_no_devices = calc_bcn_bio_v2_reference(base_params)

        # Test with ICD
        params_with_icd = base_params.copy()
        params_with_icd["icd"] = 1
        ref_with_icd = calc_bcn_bio_v2_reference(params_with_icd)

        # Test with CRT
        params_with_crt = base_params.copy()
        params_with_crt["crt"] = 1
        ref_with_crt = calc_bcn_bio_v2_reference(params_with_crt)

        # Devices should reduce mortality
        self.assertLess(ref_with_icd, ref_no_devices, "ICD should reduce mortality")
        self.assertLess(ref_with_crt, ref_no_devices, "CRT should reduce mortality")

    def test_diabetes_impact(self):
        """Test diabetes impact on mortality risk."""
        base_params = BCNBioV2Parameters(
            age=68,
            gender_f=0,
            nyha=2,
            lv_ef=40,
            sodium=139,
            egfr=50.0,
            hb=13.0,
            furosemide2=0,
            statin=1,
            acei_arb=1,
            betablock=1,
            hf_duration=24,
            diabetes=0,
            prev_admission=0,
            mra=0,
            icd=0,
            crt=0,
            arni=0,
            ntprobnp=0.0,
            hstnt=0.0,
            st2=0.0,
        )

        # Test without diabetes
        ref_no_diabetes = calc_bcn_bio_v2_reference(base_params)

        # Test with diabetes
        params_with_diabetes = base_params.copy()
        params_with_diabetes["diabetes"] = 1
        ref_with_diabetes = calc_bcn_bio_v2_reference(params_with_diabetes)

        # Diabetes should increase mortality
        self.assertGreater(ref_with_diabetes, ref_no_diabetes, "Diabetes should increase mortality")

    def test_previous_admission_impact(self):
        """Test previous HF hospitalization impact on mortality risk."""
        base_params = BCNBioV2Parameters(
            age=68,
            gender_f=0,
            nyha=2,
            lv_ef=40,
            sodium=139,
            egfr=50.0,
            hb=13.0,
            furosemide2=0,
            statin=1,
            acei_arb=1,
            betablock=1,
            hf_duration=24,
            diabetes=0,
            prev_admission=0,
            mra=0,
            icd=0,
            crt=0,
            arni=0,
            ntprobnp=0.0,
            hstnt=0.0,
            st2=0.0,
        )

        # Test without previous admission
        ref_no_admission = calc_bcn_bio_v2_reference(base_params)

        # Test with previous admission
        params_with_admission = base_params.copy()
        params_with_admission["prev_admission"] = 1
        ref_with_admission = calc_bcn_bio_v2_reference(params_with_admission)

        # Previous admission should increase mortality
        self.assertGreater(
            ref_with_admission,
            ref_no_admission,
            "Previous HF hospitalization should increase mortality",
        )

    def test_random_parameters(self):
        """Test Python implementation against R reference with random parameters (10 iterations)."""
        for i in range(10):
            with self.subTest(iteration=i):
                params = generate_bcn_bio_v2_parameters()

                # Force clinical-only model (no biomarkers)
                params["ntprobnp"] = 0.0
                params["hstnt"] = 0.0
                params["st2"] = 0.0

                ref_mortality = calc_bcn_bio_v2_reference(params)
                ref_percent = ref_mortality * 100

                # Convert to Python parameter names
                python_params = {
                    "age": params["age"],
                    "female": params["gender_f"] == 1,
                    "nyha": params["nyha"],
                    "lvef": params["lv_ef"],
                    "sodium": params["sodium"],
                    "egfr": params["egfr"],
                    "hb": params["hb"],
                    "furosemide/torasemide": params["furosemide2"] == 1,
                    "statin treatment": params["statin"] == 1,
                    "acei/arb": params["acei_arb"] == 1,
                    "betablocker": params["betablock"] == 1,
                    "hf duration": params["hf_duration"],
                    "diabetes": params["diabetes"] == 1,
                    "prev_admission": params["prev_admission"] == 1,
                    "mra": params["mra"] == 1,
                    "icd": params["icd"] == 1,
                    "crt": params["crt"] == 1,
                    "arni": params["arni"] == 1,
                    "ntprobnp": 0.0,
                    "hs-ctnt": 0.0,
                    "st2": 0.0,
                }

                python_score = bcn_bio(python_params, model=1, target_year=1)
                python_percent = python_score.score

                self.assertAlmostEqual(
                    python_percent,
                    ref_percent,
                    places=2,
                    msg=f"Iteration {i}: Python: {python_percent:.4f}%, Reference: {ref_percent:.4f}%",
                )


if __name__ == "__main__":
    unittest.main()
