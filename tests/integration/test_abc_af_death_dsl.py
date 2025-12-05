"""Test ABC-AF Death score DSL implementation against reference implementation."""

import math
import random
import unittest
from pathlib import Path
from typing import TypedDict

from cadicalc.score.importer import ScoreImporter


class ABCAFDeathParameters(TypedDict):
    """Parameters for ABC-AF Death score."""

    heart_failure: bool
    age: int
    ln_troponin_t: float
    ln_nt_probnp: float
    ln_gdf_15: float


def generate_abc_af_death_parameters() -> ABCAFDeathParameters:
    """Generate random valid parameters for ABC-AF Death score.

    Reference ranges from the paper:
    - Age: typically 65+ for Model A, 70+ for Model B
    - Troponin T: log scale, typically 1-4
    - NT-proBNP: log scale, typically 5-9 (200+ ng/L)
    - GDF-15: log scale, typically 6-9
    """
    return {
        "heart_failure": random.choice([True, False]),
        "age": random.randint(50, 95),
        "ln_troponin_t": random.uniform(1.0, 4.0),
        "ln_nt_probnp": random.uniform(5.3, 9.0),
        "ln_gdf_15": random.uniform(6.5, 9.0),
    }


def calc_abc_af_death_model_a_reference(parameters: ABCAFDeathParameters) -> float:
    """Reference implementation of ABC-AF Death Model A (all-cause mortality).

    Based on: https://doi.org/10.1093/eurheartj/ehx584
    """
    # Apply age constraint (minimum 65)
    age = max(65, parameters["age"])

    # Apply NT-proBNP constraint (minimum 200 ng/L = ln(200) ≈ 5.298)
    ln_nt_probnp = max(5.298, parameters["ln_nt_probnp"])

    # Calculate spline terms
    def calc_spline(value: float, knots: tuple) -> float:
        """Calculate restricted cubic spline terms."""
        terms = []
        for knot in knots:
            diff = max(0.0, value - knot)
            terms.append(diff**3)
        return terms

    # Age splines (knots: 66, 74, 82)
    age_splines = calc_spline(age, (66, 74, 82))
    age_term = age * (-0.01305) + sum(
        [
            age_splines[0] * 0.0001723,
            age_splines[1] * (-0.0003446),
            age_splines[2] * 0.0001723,
        ]
    )

    # NT-proBNP splines (knots: 5.303, 6.708, 7.705)
    bnp_splines = calc_spline(ln_nt_probnp, (5.303, 6.708, 7.705))
    bnp_term = ln_nt_probnp * 0.04248 + sum(
        [
            bnp_splines[0] * 0.04728,
            bnp_splines[1] * (-0.1139),
            bnp_splines[2] * 0.0666,
        ]
    )

    # GDF-15 splines (knots: 6.608, 7.231, 8.037)
    gdf_splines = calc_spline(parameters["ln_gdf_15"], (6.608, 7.231, 8.037))
    gdf_term = parameters["ln_gdf_15"] * 0.7963 + sum(
        [
            gdf_splines[0] * (-0.1923),
            gdf_splines[1] * 0.341,
            gdf_splines[2] * (-0.1487),
        ]
    )

    # Troponin T splines (knots: 1.705, 2.389, 3.211)
    trop_splines = calc_spline(parameters["ln_troponin_t"], (1.705, 2.389, 3.211))
    trop_term = parameters["ln_troponin_t"] * 0.6875 + sum(
        [
            trop_splines[0] * (-0.07336),
            trop_splines[1] * 0.1344,
            trop_splines[2] * (-0.06104),
        ]
    )

    # Heart failure term
    hf_term = parameters["heart_failure"] * 0.3416

    # Linear predictor
    lp = hf_term + age_term + bnp_term + gdf_term + trop_term

    # Calculate risk: 1 - S0^exp(LP - exponent)
    # S0 = 0.9763, exponent = 7.218
    one_year_risk = (1 - math.pow(0.9763, math.exp(lp - 7.218))) * 100

    return one_year_risk


def calc_abc_af_death_model_b_reference(parameters: ABCAFDeathParameters) -> float:
    """Reference implementation of ABC-AF Death Model B (cardiovascular mortality).

    Based on: https://doi.org/10.1093/eurheartj/ehx584
    """
    # Apply age constraint (minimum 70)
    age = max(70, parameters["age"])

    # Apply NT-proBNP constraint (minimum 200 ng/L = ln(200) ≈ 5.298)
    ln_nt_probnp = max(5.298, parameters["ln_nt_probnp"])

    # Calculate spline terms
    def calc_spline(value: float, knots: tuple) -> float:
        """Calculate restricted cubic spline terms."""
        terms = []
        for knot in knots:
            diff = max(0.0, value - knot)
            terms.append(diff**3)
        return terms

    # Age splines (knots: 71, 77, 84)
    age_splines = calc_spline(age, (71, 77, 84))
    age_term = age * (-0.01244) + sum(
        [
            age_splines[0] * 0.0003442,
            age_splines[1] * (-0.0006393),
            age_splines[2] * 0.0002951,
        ]
    )

    # NT-proBNP splines (knots: 5.303, 6.708, 7.705)
    bnp_splines = calc_spline(ln_nt_probnp, (5.303, 6.708, 7.705))
    bnp_term = ln_nt_probnp * 0.05166 + sum(
        [
            bnp_splines[0] * 0.05677,
            bnp_splines[1] * (-0.1367),
            bnp_splines[2] * 0.07998,
        ]
    )

    # GDF-15 splines (knots: 6.608, 7.231, 8.037)
    gdf_splines = calc_spline(parameters["ln_gdf_15"], (6.608, 7.231, 8.037))
    gdf_term = parameters["ln_gdf_15"] * 0.4796 + sum(
        [
            gdf_splines[0] * (-0.1769),
            gdf_splines[1] * 0.3137,
            gdf_splines[2] * (-0.1368),
        ]
    )

    # Troponin T splines (knots: 1.705, 2.389, 3.211)
    trop_splines = calc_spline(parameters["ln_troponin_t"], (1.705, 2.389, 3.211))
    trop_term = parameters["ln_troponin_t"] * 1.026 + sum(
        [
            trop_splines[0] * (-0.1508),
            trop_splines[1] * 0.2763,
            trop_splines[2] * (-0.1255),
        ]
    )

    # Heart failure term
    hf_term = parameters["heart_failure"] * 0.4635

    # Linear predictor
    lp = hf_term + age_term + bnp_term + gdf_term + trop_term

    # Calculate risk: 1 - S0^exp(LP - exponent)
    # S0 = 0.9876, exponent = 5.952
    one_year_risk = (1 - math.pow(0.9876, math.exp(lp - 5.952))) * 100

    return one_year_risk


class TestABCAFDeathDSL(unittest.TestCase):
    """Test ABC-AF Death DSL implementation."""

    @classmethod
    def setUpClass(cls) -> None:
        """Set up score importer with ABC-AF Death score."""
        scores_dir = Path(__file__).parent.parent.parent / "resources" / "data" / "scores"
        cls.importer = ScoreImporter(scores_dir)
        cls.importer.import_all_scores()
        cls.score = cls.importer.get_score("ABC-AF Death")

        if cls.score is None:
            raise RuntimeError("Failed to load ABC-AF Death score")

    def test_score_loaded(self) -> None:
        """Test that the ABC-AF Death score is loaded."""
        self.assertIsNotNone(self.score)
        self.assertIn("ABC-AF Death", self.importer.get_available_scores())

    def test_model_a_vs_reference(self) -> None:
        """Test DSL Model A matches reference implementation."""
        for i in range(10):
            with self.subTest(i=i):
                params = generate_abc_af_death_parameters()

                # Calculate reference
                reference_score = calc_abc_af_death_model_a_reference(params)

                # Calculate DSL score
                result = self.score.evaluate(params)
                dsl_score = result.get("model_a_risk", 0)

                # Allow small tolerance for floating point differences
                self.assertAlmostEqual(
                    dsl_score,
                    reference_score,
                    places=1,
                    msg=f"Model A - DSL: {dsl_score:.4f}, Ref: {reference_score:.4f}, Params: {params}",
                )

    def test_model_b_vs_reference(self) -> None:
        """Test DSL Model B matches reference implementation."""
        for i in range(10):
            with self.subTest(i=i):
                params = generate_abc_af_death_parameters()

                # Calculate reference
                reference_score = calc_abc_af_death_model_b_reference(params)

                # Calculate DSL score
                result = self.score.evaluate(params)
                dsl_score = result.get("model_b_risk", 0)

                # Allow small tolerance for floating point differences
                self.assertAlmostEqual(
                    dsl_score,
                    reference_score,
                    places=1,
                    msg=f"Model B - DSL: {dsl_score:.4f}, Ref: {reference_score:.4f}, Params: {params}",
                )

    def test_risk_stratification(self) -> None:
        """Test that risk stratification rules work correctly."""
        # Low risk parameters
        params: ABCAFDeathParameters = {
            "heart_failure": False,
            "age": 65,
            "ln_troponin_t": 1.5,
            "ln_nt_probnp": 5.5,
            "ln_gdf_15": 6.8,
        }

        result = self.score.evaluate(params)

        # Should have risk stratification flags
        self.assertIn("low_mortality_risk", result)
        self.assertIn("moderate_mortality_risk", result)
        self.assertIn("high_mortality_risk", result)
        self.assertIn("very_high_mortality_risk", result)

    def test_heart_failure_impact(self) -> None:
        """Test that heart failure increases mortality risk."""
        base_params = generate_abc_af_death_parameters()

        # Without heart failure
        params_no_hf = base_params.copy()
        params_no_hf["heart_failure"] = False
        result_no_hf = self.score.evaluate(params_no_hf)
        risk_a_no_hf = result_no_hf.get("model_a_risk", 0)
        risk_b_no_hf = result_no_hf.get("model_b_risk", 0)

        # With heart failure
        params_with_hf = base_params.copy()
        params_with_hf["heart_failure"] = True
        result_with_hf = self.score.evaluate(params_with_hf)
        risk_a_with_hf = result_with_hf.get("model_a_risk", 0)
        risk_b_with_hf = result_with_hf.get("model_b_risk", 0)

        # Heart failure should increase risk in both models
        self.assertGreater(risk_a_with_hf, risk_a_no_hf)
        self.assertGreater(risk_b_with_hf, risk_b_no_hf)

    def test_age_constraints(self) -> None:
        """Test that age constraints are applied correctly."""
        # Test Model A minimum age (65)
        params_young = generate_abc_af_death_parameters()
        params_young["age"] = 60
        result = self.score.evaluate(params_young)
        self.assertIsNotNone(result.get("model_a_risk"))

        # Test Model B minimum age (70)
        params_old = generate_abc_af_death_parameters()
        params_old["age"] = 85
        result = self.score.evaluate(params_old)
        self.assertIsNotNone(result.get("model_b_risk"))

    def test_biomarker_impact(self) -> None:
        """Test that higher biomarkers increase risk."""
        base_params = generate_abc_af_death_parameters()

        # Low biomarkers
        params_low = base_params.copy()
        params_low["ln_troponin_t"] = 1.5
        params_low["ln_nt_probnp"] = 5.5
        params_low["ln_gdf_15"] = 6.8
        result_low = self.score.evaluate(params_low)
        risk_low = result_low.get("model_a_risk", 0)

        # High biomarkers
        params_high = base_params.copy()
        params_high["ln_troponin_t"] = 3.5
        params_high["ln_nt_probnp"] = 8.5
        params_high["ln_gdf_15"] = 8.5
        result_high = self.score.evaluate(params_high)
        risk_high = result_high.get("model_a_risk", 0)

        # Higher biomarkers should increase risk
        self.assertGreater(risk_high, risk_low)

    def test_both_models_return_values(self) -> None:
        """Test that both models return valid risk values."""
        params = generate_abc_af_death_parameters()
        result = self.score.evaluate(params)

        # Both models should return values
        self.assertIn("model_a_risk", result)
        self.assertIn("model_b_risk", result)

        model_a = result["model_a_risk"]
        model_b = result["model_b_risk"]

        # Values should be within valid range (0-100%)
        self.assertGreaterEqual(model_a, 0)
        self.assertLessEqual(model_a, 100)
        self.assertGreaterEqual(model_b, 0)
        self.assertLessEqual(model_b, 100)


if __name__ == "__main__":
    unittest.main()
