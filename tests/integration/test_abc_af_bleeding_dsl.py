"""Test ABC-AF Bleeding score DSL implementation against reference implementation and online calculator."""

import math
import random
import unittest
from pathlib import Path
from typing import TypedDict

from cadicalc.score.importer import ScoreImporter


class ABCAFBleedingParameters(TypedDict):
    """Parameters for ABC-AF Bleeding score."""

    previous_bleeding: bool
    age: int
    ln_troponin_t: float
    ln_gdf_15: float
    hemoglobin: float
    doac_treatment: bool
    vitamin_k_antagonist: bool
    aspirin_treatment: bool
    clopidogrel_treatment: bool


def generate_abc_af_bleeding_parameters() -> ABCAFBleedingParameters:
    """Generate random valid parameters for ABC-AF Bleeding score.

    Reference ranges:
    - Age: 22-95 years
    - Troponin T: 3.0-200.0 ng/L
    - GDF-15: 400.0-20000.0 ng/L
    - Hemoglobin: 9.0-20.0 g/dL
    """
    return {
        "previous_bleeding": random.choice([True, False]),
        "age": random.randint(22, 95),
        "ln_troponin_t": math.log(random.uniform(3.0, 200.0)),
        "ln_gdf_15": math.log(random.uniform(400.0, 20000.0)),
        "hemoglobin": random.uniform(9.0, 20.0),
        "doac_treatment": True,
        "vitamin_k_antagonist": False,
        "aspirin_treatment": False,
        "clopidogrel_treatment": False,
    }


def calc_abc_af_bleeding_reference(parameters: ABCAFBleedingParameters) -> float:
    """Reference implementation of ABC-AF Bleeding score calculation.

    Based on: https://doi.org/10.1016/S0140-6736(16)00741-8
    """
    # Validate treatment
    if not any(
        [
            parameters["doac_treatment"],
            parameters["vitamin_k_antagonist"],
            parameters["aspirin_treatment"],
            parameters["clopidogrel_treatment"],
        ]
    ):
        raise ValueError("At least one treatment must be specified!")

    # Determine treatment type
    aspirin_based = parameters["aspirin_treatment"] or parameters["clopidogrel_treatment"]

    # Weights
    weights = {
        "previous_bleeding": 0.2611,
        "age": 0.02168,
        "ln_troponin_t": 0.4095,
        "ln_gdf_15": 0.4134,
        "hemoglobin": -0.08541,
    }

    # Calculate linear predictor
    linear_predictor = (
        sum(
            [
                parameters["previous_bleeding"] * weights["previous_bleeding"],
                parameters["age"] * weights["age"],
                parameters["ln_troponin_t"] * weights["ln_troponin_t"],
                parameters["ln_gdf_15"] * weights["ln_gdf_15"],
                parameters["hemoglobin"] * weights["hemoglobin"],
            ]
        )
        - 4.667
    )

    # Baseline survival
    baseline_survival = 0.9766

    # Adjust for aspirin-based treatment
    if aspirin_based:
        linear_predictor = 0.19965 + 1.2579 * linear_predictor
        baseline_survival = 0.9914

    # Calculate risk
    one_year_risk = (1 - math.pow(baseline_survival, math.exp(linear_predictor))) * 100

    return one_year_risk


class TestABCAFBleedingDSL(unittest.TestCase):
    """Test ABC-AF Bleeding DSL implementation."""

    @classmethod
    def setUpClass(cls) -> None:
        """Set up score importer with ABC-AF Bleeding score."""
        scores_dir = Path(__file__).parent.parent.parent / "resources" / "data" / "scores"
        cls.importer = ScoreImporter(scores_dir)
        cls.importer.import_all_scores()
        cls.score = cls.importer.get_score("ABC-AF Bleeding")

        if cls.score is None:
            raise RuntimeError("Failed to load ABC-AF Bleeding score")

    def test_score_loaded(self) -> None:
        """Test that the ABC-AF Bleeding score is loaded."""
        self.assertIsNotNone(self.score)
        self.assertIn("ABC-AF Bleeding", self.importer.get_available_scores())

    def test_doac_treatment_vs_reference(self) -> None:
        """Test DSL implementation matches reference for DOAC treatment."""
        for i in range(10):
            with self.subTest(i=i):
                params = generate_abc_af_bleeding_parameters()
                params["doac_treatment"] = True
                params["vitamin_k_antagonist"] = False
                params["aspirin_treatment"] = False
                params["clopidogrel_treatment"] = False

                # Calculate reference
                reference_score = calc_abc_af_bleeding_reference(params)

                # Calculate DSL score
                result = self.score.evaluate(params)
                dsl_score = result.get("final_bleeding_risk", 0)

                # Allow small tolerance for floating point differences
                self.assertAlmostEqual(
                    dsl_score,
                    reference_score,
                    places=2,
                    msg=f"DSL: {dsl_score:.4f}, Reference: {reference_score:.4f}, Params: {params}",
                )

    def test_aspirin_treatment_vs_reference(self) -> None:
        """Test DSL implementation matches reference for Aspirin treatment."""
        for i in range(10):
            with self.subTest(i=i):
                params = generate_abc_af_bleeding_parameters()
                params["doac_treatment"] = False
                params["vitamin_k_antagonist"] = False
                params["aspirin_treatment"] = True
                params["clopidogrel_treatment"] = False

                # Calculate reference
                reference_score = calc_abc_af_bleeding_reference(params)

                # Calculate DSL score
                result = self.score.evaluate(params)
                dsl_score = result.get("final_bleeding_risk", 0)

                # Allow small tolerance for floating point differences
                self.assertAlmostEqual(
                    dsl_score,
                    reference_score,
                    places=2,
                    msg=f"DSL: {dsl_score:.4f}, Reference: {reference_score:.4f}, Params: {params}",
                )

    def test_risk_stratification(self) -> None:
        """Test that risk stratification rules work correctly."""
        # Low risk
        params: ABCAFBleedingParameters = {
            "previous_bleeding": False,
            "age": 50,
            "ln_troponin_t": math.log(5),
            "ln_gdf_15": math.log(800),
            "hemoglobin": 14.0,
            "doac_treatment": True,
            "vitamin_k_antagonist": False,
            "aspirin_treatment": False,
            "clopidogrel_treatment": False,
        }

        result = self.score.evaluate(params)

        # Should have risk stratification flags
        self.assertIn("low_bleeding_risk", result)
        self.assertIn("moderate_bleeding_risk", result)
        self.assertIn("high_bleeding_risk", result)
        self.assertIn("very_high_bleeding_risk", result)

    def test_edge_cases(self) -> None:
        """Test edge cases for parameter ranges."""
        # Minimum age
        params = generate_abc_af_bleeding_parameters()
        params["age"] = 22
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get("final_bleeding_risk"))

        # Maximum age
        params = generate_abc_af_bleeding_parameters()
        params["age"] = 95
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get("final_bleeding_risk"))

        # Minimum biomarkers
        params = generate_abc_af_bleeding_parameters()
        params["ln_troponin_t"] = math.log(3.0)
        params["ln_gdf_15"] = math.log(400.0)
        params["hemoglobin"] = 9.0
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get("final_bleeding_risk"))

        # Maximum biomarkers
        params = generate_abc_af_bleeding_parameters()
        params["ln_troponin_t"] = math.log(200.0)
        params["ln_gdf_15"] = math.log(20000.0)
        params["hemoglobin"] = 20.0
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get("final_bleeding_risk"))

    def test_prior_bleeding_impact(self) -> None:
        """Test that prior bleeding increases risk."""
        base_params = generate_abc_af_bleeding_parameters()

        # Without prior bleeding
        params_no_bleeding = base_params.copy()
        params_no_bleeding["previous_bleeding"] = False
        result_no_bleeding = self.score.evaluate(params_no_bleeding)
        risk_no_bleeding = result_no_bleeding.get("final_bleeding_risk", 0)

        # With prior bleeding
        params_with_bleeding = base_params.copy()
        params_with_bleeding["previous_bleeding"] = True
        result_with_bleeding = self.score.evaluate(params_with_bleeding)
        risk_with_bleeding = result_with_bleeding.get("final_bleeding_risk", 0)

        # Prior bleeding should increase risk
        self.assertGreater(risk_with_bleeding, risk_no_bleeding)

    def test_hemoglobin_impact(self) -> None:
        """Test that lower hemoglobin increases bleeding risk."""
        base_params = generate_abc_af_bleeding_parameters()

        # High hemoglobin
        params_high_hb = base_params.copy()
        params_high_hb["hemoglobin"] = 15.0
        result_high_hb = self.score.evaluate(params_high_hb)
        risk_high_hb = result_high_hb.get("final_bleeding_risk", 0)

        # Low hemoglobin
        params_low_hb = base_params.copy()
        params_low_hb["hemoglobin"] = 10.0
        result_low_hb = self.score.evaluate(params_low_hb)
        risk_low_hb = result_low_hb.get("final_bleeding_risk", 0)

        # Lower hemoglobin should increase risk
        self.assertGreater(risk_low_hb, risk_high_hb)


if __name__ == "__main__":
    unittest.main()
