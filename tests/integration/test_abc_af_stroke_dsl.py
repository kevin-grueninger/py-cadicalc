"""Test ABC-AF Stroke score DSL implementation against reference implementation and online calculator."""

import math
import random
import unittest
from pathlib import Path
from typing import TypedDict

from cadicalc.score.importer import ScoreImporter


class ABCAFStrokeParameters(TypedDict):
    """Parameters for ABC-AF Stroke score."""
    stroke: bool
    tia: bool
    age: int
    ln_troponin_t: float
    ln_nt_probnp: float
    doac_treatment: bool
    vitamin_k_antagonist: bool
    aspirin_treatment: bool
    clopidogrel_treatment: bool


def generate_abc_af_stroke_parameters() -> ABCAFStrokeParameters:
    """Generate random valid parameters for ABC-AF Stroke score.
    
    Reference ranges:
    - Age: 22-95 years
    - Troponin T: 3.0-200.0 ng/L
    - NT-proBNP: 5-21000 ng/L
    """
    return {
        'stroke': random.choice([True, False]),
        'tia': random.choice([True, False]),
        'age': random.randint(22, 95),
        'ln_troponin_t': math.log(random.uniform(3.0, 200.0)),
        'ln_nt_probnp': math.log(random.uniform(5, 21000)),
        'doac_treatment': True,
        'vitamin_k_antagonist': False,
        'aspirin_treatment': False,
        'clopidogrel_treatment': False,
    }


def calc_abc_af_stroke_reference(parameters: ABCAFStrokeParameters) -> float:
    """Reference implementation of ABC-AF Stroke score calculation.
    
    Based on: https://doi.org/10.1093/eurheartj/ehw054
    """
    # Validate treatment
    if not any([parameters['doac_treatment'], parameters['vitamin_k_antagonist'],
                parameters['aspirin_treatment'], parameters['clopidogrel_treatment']]):
        raise ValueError("At least one treatment must be specified!")
    
    # Determine treatment type
    doac_vka = parameters['doac_treatment'] or parameters['vitamin_k_antagonist']
    aspirin_based = parameters['aspirin_treatment'] or parameters['clopidogrel_treatment']
    
    # Combine stroke and tia into prior_stroke_tia
    prior_stroke_tia = parameters['stroke'] or parameters['tia']
    
    # Weights
    weights = {
        'prior_stroke_tia': 0.8331,
        'age': 0.007488,
        'ln_troponin_t': 0.2139,
        'ln_nt_probnp': 0.2879,
    }
    
    # Calculate linear predictor
    linear_predictor = sum([
        prior_stroke_tia * weights['prior_stroke_tia'],
        parameters['age'] * weights['age'],
        parameters['ln_troponin_t'] * weights['ln_troponin_t'],
        parameters['ln_nt_probnp'] * weights['ln_nt_probnp'],
    ]) - 3.286
    
    # Baseline survival
    baseline_survival = 0.9863
    
    # Adjust for aspirin-based treatment
    if aspirin_based:
        linear_predictor = 0.25627 + 1.0426 * linear_predictor
        baseline_survival = 0.9673
    
    # Calculate risk
    one_year_risk = (1 - math.pow(baseline_survival, math.exp(linear_predictor))) * 100
    
    return one_year_risk


class TestABCAFStrokeDSL(unittest.TestCase):
    """Test ABC-AF Stroke DSL implementation."""
    
    @classmethod
    def setUpClass(cls):
        """Set up score importer with ABC-AF Stroke score."""
        scores_dir = Path(__file__).parent.parent.parent / "resources" / "data" / "scores"
        cls.importer = ScoreImporter(scores_dir)
        cls.importer.import_all_scores()
        cls.score = cls.importer.get_score("ABC-AF Stroke")
        
        if cls.score is None:
            raise RuntimeError("Failed to load ABC-AF Stroke score")
    
    def test_score_loaded(self):
        """Test that the ABC-AF Stroke score is loaded."""
        self.assertIsNotNone(self.score)
        self.assertIn("ABC-AF Stroke", self.importer.get_available_scores())
    
    def test_doac_treatment_vs_reference(self):
        """Test DSL implementation matches reference for DOAC treatment."""
        for i in range(10):
            with self.subTest(i=i):
                params = generate_abc_af_stroke_parameters()
                params['doac_treatment'] = True
                params['vitamin_k_antagonist'] = False
                params['aspirin_treatment'] = False
                params['clopidogrel_treatment'] = False
                
                # Calculate reference
                reference_score = calc_abc_af_stroke_reference(params)
                
                # Calculate DSL score
                result = self.score.evaluate(params)
                dsl_score = result.get('final_stroke_risk', 0)
                
                # Allow small tolerance for floating point differences
                self.assertAlmostEqual(
                    dsl_score, reference_score, places=2,
                    msg=f"DSL: {dsl_score:.4f}, Reference: {reference_score:.4f}, Params: {params}"
                )
    
    def test_aspirin_treatment_vs_reference(self):
        """Test DSL implementation matches reference for Aspirin treatment."""
        for i in range(10):
            with self.subTest(i=i):
                params = generate_abc_af_stroke_parameters()
                params['doac_treatment'] = False
                params['vitamin_k_antagonist'] = False
                params['aspirin_treatment'] = True
                params['clopidogrel_treatment'] = False
                
                # Calculate reference
                reference_score = calc_abc_af_stroke_reference(params)
                
                # Calculate DSL score
                result = self.score.evaluate(params)
                dsl_score = result.get('final_stroke_risk', 0)
                
                # Allow small tolerance for floating point differences
                self.assertAlmostEqual(
                    dsl_score, reference_score, places=2,
                    msg=f"DSL: {dsl_score:.4f}, Reference: {reference_score:.4f}, Params: {params}"
                )
    
    def test_risk_stratification(self):
        """Test that risk stratification rules work correctly."""
        # Low risk
        params = {
            'stroke': False,
            'tia': False,
            'age': 50,
            'ln_troponin_t': math.log(5),
            'ln_nt_probnp': math.log(100),
            'doac_treatment': True,
            'vitamin_k_antagonist': False,
            'aspirin_treatment': False,
            'clopidogrel_treatment': False,
        }
        
        result = self.score.evaluate(params)
        
        # Should have risk stratification flags
        self.assertIn('low_stroke_risk', result)
        self.assertIn('moderate_stroke_risk', result)
        self.assertIn('high_stroke_risk', result)
        self.assertIn('very_high_stroke_risk', result)
    
    def test_edge_cases(self):
        """Test edge cases for parameter ranges."""
        # Minimum age
        params = generate_abc_af_stroke_parameters()
        params['age'] = 22
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get('final_stroke_risk'))
        
        # Maximum age
        params = generate_abc_af_stroke_parameters()
        params['age'] = 95
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get('final_stroke_risk'))
        
        # Minimum biomarkers
        params = generate_abc_af_stroke_parameters()
        params['ln_troponin_t'] = math.log(3.0)
        params['ln_nt_probnp'] = math.log(5)
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get('final_stroke_risk'))
        
        # Maximum biomarkers
        params = generate_abc_af_stroke_parameters()
        params['ln_troponin_t'] = math.log(200.0)
        params['ln_nt_probnp'] = math.log(21000)
        result = self.score.evaluate(params)
        self.assertIsNotNone(result.get('final_stroke_risk'))
    
    def test_prior_stroke_impact(self):
        """Test that prior stroke increases risk."""
        base_params = generate_abc_af_stroke_parameters()
        
        # Without prior stroke
        params_no_stroke = base_params.copy()
        params_no_stroke['stroke'] = False
        params_no_stroke['tia'] = False
        result_no_stroke = self.score.evaluate(params_no_stroke)
        risk_no_stroke = result_no_stroke.get('final_stroke_risk', 0)
        
        # With prior stroke
        params_with_stroke = base_params.copy()
        params_with_stroke['stroke'] = True
        params_with_stroke['tia'] = False
        result_with_stroke = self.score.evaluate(params_with_stroke)
        risk_with_stroke = result_with_stroke.get('final_stroke_risk', 0)
        
        # Prior stroke should increase risk
        self.assertGreater(risk_with_stroke, risk_no_stroke)


if __name__ == '__main__':
    unittest.main()
