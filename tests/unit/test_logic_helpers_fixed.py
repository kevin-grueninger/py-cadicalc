"""Unit tests for logic helper functions."""

import pytest
from unittest.mock import MagicMock, patch
from datetime import date
from cadicalc.logic import (
    chf_from_parameters,
    _bcn_beta,
    _rename_keys,
    _bcn_median,
    _bcn_clamp_range,
    cardiovascular_model,
    non_cardiovascular_model,
    _dict_vec_mul,  
    _dict_mul,
    smart2,
    Score
)
from cadicalc.patient import Parameters, HeartInsufficiency, Sex
from cadicalc.country import Region

# Import NyhaStage from nested class
NyhaStage = HeartInsufficiency.NyhaStage


class TestChfFromParameters:
    """Test the chf_from_parameters function."""
    
    def test_chf_with_low_lvef(self) -> None:
        """Test CHF detection with low LVEF."""
        heart_insufficiency = HeartInsufficiency(
            first_diagnosis=date(2020, 1, 1),
            nyha_stage=NyhaStage.StageI,
            treatment_in_hospital=False
        )
        
        # Mock Parameters class since it has many required arguments
        params = MagicMock()
        params.heart_insufficiency = heart_insufficiency
        params.lvef = 35.0  # Below 40%
        
        result = chf_from_parameters(params)
        assert result is True

    def test_chf_with_nyha_stage_3(self) -> None:
        """Test CHF detection with NYHA stage 3."""
        heart_insufficiency = HeartInsufficiency(
            first_diagnosis=date(2020, 1, 1),
            nyha_stage=NyhaStage.StageIII,
            treatment_in_hospital=False  
        )
        
        # Mock Parameters class since it has many required arguments
        params = MagicMock()
        params.heart_insufficiency = heart_insufficiency
        params.lvef = 50.0  # Normal LVEF
        
        # The function expects nyha_stage to be numeric (enum.value)
        heart_insufficiency.nyha_stage = NyhaStage.StageIII.value  # This is 3
        
        result = chf_from_parameters(params)
        assert result is True

    def test_chf_missing_heart_insufficiency(self) -> None:
        """Test CHF detection with missing heart insufficiency data."""
        # Mock Parameters class since it has many required arguments
        params = MagicMock()
        params.heart_insufficiency = None
        params.lvef = 50.0
        
        with pytest.raises(ValueError, match="HeartInsufficiency data is missing"):
            chf_from_parameters(params)


class TestBcnBetaHelpers:
    """Test BCN beta coefficient helper functions."""

    @patch('cadicalc.logic.resource.ResourceManager.instance')
    def test_bcn_beta_loads_coefficients(self, mock_rm_instance: MagicMock) -> None:
        """Test that _bcn_beta loads coefficients correctly."""
        # Mock CSV data without header (or the function expects actual data rows only)
        mock_csv_data = [
            ["age", "0.1", "0.2", "0.3"],
            ["sex", "0.4", "0.5", "0.6"],
            ["diabetes", "0.7", "0.8", "0.9"]
        ]
        mock_rm = MagicMock()
        mock_rm_instance.return_value = mock_rm
        mock_rm.get_resource.return_value = mock_csv_data
        
        result = _bcn_beta()
        
        # Should be a dictionary indexed by model
        assert isinstance(result, dict)
        # Should have 3 models (columns 1, 2, 3)
        assert len(result) == 3
        # First model should have parameters
        assert "age" in result[0]
        assert result[0]["age"] == pytest.approx(0.1)

    def test_rename_keys_mapping(self) -> None:
        """Test the _rename_keys function mapping."""
        # Test with a single dictionary (as used in the actual code)
        input_dict = {
            "ejection fraction": 1.0,
            "statins": 2.0,
            "furosemide dose 1": 3.0,
            "betablocker": 6.0,
            "other_key": 7.0
        }
        
        result = _rename_keys(input_dict)
        
        # Check renamed keys
        assert result["lvef"] == pytest.approx(1.0)
        assert result["statin treatment"] == pytest.approx(2.0)
        assert result["furosemide/torasemide"] == pytest.approx(3.0)
        assert result["beta blocker treatment"] == pytest.approx(6.0)
        # Unmapped keys should remain
        assert result["other_key"] == pytest.approx(7.0)

    def test_bcn_median_returns_numeric(self) -> None:
        """Test _bcn_median returns numeric values."""
        # Test with keys that exist in _bcn_bio_parameter_limits
        test_keys = ["age", "lvef", "sodium", "hemoglobin"]
        for key in test_keys:
            result = _bcn_median(key)
            assert isinstance(result, (int, float))
            assert result > 0  # All medical parameters should be positive

    def test_bcn_clamp_range_constrains_values(self) -> None:
        """Test _bcn_clamp_range constrains values correctly."""
        # Test with 'age' which has limits (35, 88, 70.3)
        assert _bcn_clamp_range(30, "age") == 35  # Below minimum
        assert _bcn_clamp_range(70, "age") == 70  # Within range
        assert _bcn_clamp_range(100, "age") == 88  # Above maximum


class TestCardiovascularModels:
    """Test cardiovascular model functions."""

    @patch('cadicalc.logic.Region')
    def test_cardiovascular_model_basic(self, mock_region_class: MagicMock) -> None:
        """Test cardiovascular_model with proper parameters."""
        # Create mock region instances
        netherlands = MagicMock()
        usa = MagicMock()
        mock_region_class.Netherlands = netherlands
        mock_region_class.United_States_of_America = usa
        
        # Make the region parameter we pass equal to the mocked Netherlands
        region_param = netherlands
        
        result = cardiovascular_model(
            sex=Sex.Male,
            smoking=True,
            diabetes_mellitus=False,
            systolic_bp=140,
            cholesterol_total=200,
            creatinine=1,
            nyha_stage=1,
            atrial_fibrillation=False,
            congestive_hf=False,
            geograpgic_region=region_param
        )
        
        assert isinstance(result, (int, float))

    @patch('cadicalc.logic.Region')
    def test_non_cardiovascular_model_basic(self, mock_region_class: MagicMock) -> None:
        """Test non_cardiovascular_model with proper parameters."""
        # Create mock region instances
        netherlands = MagicMock()
        usa = MagicMock()
        mock_region_class.Netherlands = netherlands
        mock_region_class.United_States_of_America = usa
        
        # Make the region parameter we pass equal to the mocked USA
        region_param = usa
        
        result = non_cardiovascular_model(
            sex=Sex.Female,
            smoking=False,
            age=65,
            diabetes_mellitus=True,
            systolic_bp=130,
            cholesterol_total=180,
            creatinine=1,
            nyha_stage=2,
            atrial_fibrillation=True,
            congestive_hf=True,
            geograpgic_region=region_param
        )
        
        assert isinstance(result, (int, float))


class TestDictOperations:
    """Test dictionary operation helper functions."""

    def test_dict_vec_mul_basic(self) -> None:
        """Test _dict_vec_mul with matching keys."""
        d1 = {"a": 2.0, "b": 3.0, "c": 4.0}
        d2 = {"a": 1.5, "b": 2.0, "c": 0.5}
        
        result = _dict_vec_mul(d1, d2)
        
        expected = {"a": 3.0, "b": 6.0, "c": 2.0}
        for key in expected:
            assert result[key] == pytest.approx(expected[key])

    def test_dict_vec_mul_assertion_error(self) -> None:
        """Test _dict_vec_mul raises assertion for missing keys."""
        d1 = {"a": 2.0, "b": 3.0}
        d2 = {"a": 1.5}  # Missing 'b'
        
        with pytest.raises(AssertionError):
            _dict_vec_mul(d1, d2)

    def test_dict_mul_basic(self) -> None:
        """Test _dict_mul with matching keys."""
        d1 = {"a": 2.0, "b": 3.0, "c": 4.0}  
        d2 = {"a": 1.5, "b": 2.0, "c": 0.5}
        
        result = _dict_mul(d1, d2)
        
        # Should sum the products: (2*1.5) + (3*2) + (4*0.5) = 3 + 6 + 2 = 11
        expected = 11.0
        assert result == pytest.approx(expected)

    def test_dict_mul_key_error(self) -> None:
        """Test _dict_mul raises KeyError for missing keys."""
        d1 = {"a": 2.0, "b": 3.0}
        d2 = {"a": 1.5}  # Missing 'b'
        
        with pytest.raises(KeyError):
            _dict_mul(d1, d2)


class TestSmart2Function:
    """Test the smart2 function."""

    def test_smart2_basic_patient(self) -> None:
        """Test smart2 function with basic patient data."""
        # Create a simple patient for testing
        patient = MagicMock()
        patient.age = 65
        patient.sex = Sex.Male
        
        result = smart2(patient)
        
        # Should return a Score object
        assert isinstance(result, Score)
        assert hasattr(result, 'score')
        assert hasattr(result, 'grade')

    def test_smart2_with_none_patient(self) -> None:
        """Test smart2 function with None patient."""
        result = smart2(None)
        
        # Should handle None gracefully
        assert isinstance(result, Score)


class TestScoreClass:
    """Test the Score class."""

    def test_score_creation(self) -> None:
        """Test creating Score instances."""
        score = Score(score=5, grade=Score.Grade.INTERMEDIATE)
        
        assert score.score == 5
        assert score.grade == Score.Grade.INTERMEDIATE

    def test_score_string_representation(self) -> None:
        """Test Score string representation."""
        score = Score(score=3, grade=Score.Grade.LOW)
        
        result = str(score)
        assert "3" in result
        assert "LOW" in result

    def test_score_grade_enum_values(self) -> None:
        """Test that Grade enum has expected values."""
        # Check that the enum has expected values
        grades = list(Score.Grade)
        assert len(grades) > 0  # Should have at least one grade
        # Check specific grade values exist
        assert Score.Grade.LOW in grades
        assert Score.Grade.INTERMEDIATE in grades  
        assert Score.Grade.HIGH in grades
