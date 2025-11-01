"""Tests for the logic module."""

from typing import Generator
from unittest.mock import MagicMock, patch

import pytest

from cadicalc.logic import Score, bcn_bio, chads_vasc, smart
from cadicalc.patient import Sex


@pytest.fixture
def mock_parameters() -> Generator[MagicMock, None, None]:
    """Create mock Parameters."""
    parameters = MagicMock()
    param_dict = {
        "age": 65,
        "sex": Sex.Male,
        "lvef": 35,
        "sodium": 140,
        "egfr": 60,
        "hemoglobin": 13,
        "ntprobnp": 1500,
        "hs-ctnt": 25,
        "st2": 40,
        "hf duration": 30,
        "female": False,
        "nyha": 2,
        "furosemide/torasemide": True,
        "statin treatment": True,
        "acei/arb": True,
        "beta blocker treatment": True,
        "diabetes mellitus": False,
        "no. hospitalizations": 1,
        "mra": True,
        "icd": False,
        "crt": False,
        "arni": False,
        "sglt2i": False,
    }
    param_dict.update({"__dataclass_fields__": {key: MagicMock() for key in param_dict.keys()}})
    parameters.__dict__ = param_dict

    with patch(
        "cadicalc.patient.parameters.Parameters.__dataclass_fields__",
        {key: MagicMock() for key in param_dict.keys()},
    ):
        yield parameters


class TestChadsVasc:
    """Tests for CHA₂DS₂-VASc score calculation."""

    def test_minimal_score(self) -> None:
        """Test score calculation with minimal risk factors."""
        params = {
            "congestive_heart_failure": False,
            "arterial_hypertension": False,
            "age": 50,
            "diabetes_mellitus": False,
            "stroke": False,
            "vascular_disease": False,
            "sex": Sex.Male,
        }
        score = chads_vasc(params)
        assert score.score == 0
        assert score.grade == Score.Grade.LOW

    def test_intermediate_score(self) -> None:
        """Test score calculation with intermediate risk factors."""
        params = {
            "congestive_heart_failure": False,
            "arterial_hypertension": True,
            "age": 50,
            "diabetes_mellitus": False,
            "stroke": False,
            "vascular_disease": False,
            "sex": Sex.Male,
        }
        score = chads_vasc(params)
        assert score.score == 1
        assert score.grade == Score.Grade.INTERMEDIATE

    @pytest.mark.parametrize("age", [65, 75, 85])
    def test_age_dependent_high_score(self, age: int) -> None:
        """Test score calculation with age-dependent risk factors."""
        params = {
            "congestive_heart_failure": False,
            "arterial_hypertension": True,
            "age": age,
            "diabetes_mellitus": False,
            "stroke": False,
            "vascular_disease": False,
            "sex": Sex.Female,
        }
        score = chads_vasc(params)
        assert score.score > 2
        assert score.grade == Score.Grade.HIGH

    def test_high_score(self) -> None:
        """Test score calculation with high risk factors."""
        params = {
            "congestive_heart_failure": True,
            "arterial_hypertension": True,
            "age": 76,
            "diabetes_mellitus": True,
            "stroke": True,
            "vascular_disease": True,
            "sex": Sex.Female,
        }
        score = chads_vasc(params)
        assert score.score > 2
        assert score.grade == Score.Grade.HIGH


class TestBcnBio:
    """Tests for BCN Bio score calculation."""

    def test_missing_mandatory_fields(self) -> None:
        """Test score calculation with missing mandatory fields."""
        params = {"age": None, "female": True, "nyha": None}
        with pytest.raises(ValueError):
            bcn_bio(params, 1)

    @pytest.mark.parametrize("model", [1, 2, 3, 4, 5, 6, 7, 8])
    def test_valid_model_calculation(self, mock_parameters: MagicMock, model: int) -> None:
        """Test score calculation for all valid models."""
        score = bcn_bio(mock_parameters.__dict__, model)  # type: ignore
        assert isinstance(score, Score)
        assert isinstance(score.score, float)
        assert score.score > 0

    def test_median_fallback(self, mock_parameters: MagicMock) -> None:
        """Test fallback to median values for missing optional parameters."""
        params = mock_parameters.__dict__
        params["lvef"] = None
        score = bcn_bio(params, 1)
        assert isinstance(score, Score)
        assert score.score > 0


class TestSmart:
    """Tests for SMART score calculation."""

    def test_invalid_hs_crp(self) -> None:
        """Test score calculation with invalid hs-crp value."""
        params = {
            "age": 65,
            "male": True,
            "smoking": False,
            "diabetes mellitus": False,
            "systolic bp": 120,
            "coronary heart disease": False,
            "cerebrovascular disease": False,
            "peripheral arterial disease": False,
            "abdominal aortic aneurysm": False,
            "hf duration": 12,
            "hdl cholesterol": 50,
            "total cholesterol": 180,
            "egfr": 60,
            "hs-crp": 0,  # Invalid value
            "antithrombotic": True,
        }
        with pytest.raises(ValueError):
            smart(params)

    def test_valid_calculation(self) -> None:
        """Test score calculation with valid parameters."""
        params = {
            "age": 65,
            "male": True,
            "smoking": False,
            "diabetes mellitus": False,
            "systolic bp": 120,
            "coronary heart disease": False,
            "cerebrovascular disease": False,
            "peripheral arterial disease": False,
            "abdominal aortic aneurysm": False,
            "hf duration": 12,
            "hdl cholesterol": 50,
            "total cholesterol": 180,
            "egfr": 60,
            "hs-crp": 2.5,
            "antithrombotic": True,
        }
        score = smart(params)
        assert isinstance(score, Score)
        assert isinstance(score.score, float)
        assert 0 <= score.score <= 100

    def test_no_antithrombotic(self) -> None:
        """Test score calculation without antithrombotic medication."""
        params = {
            "age": 65,
            "male": True,
            "smoking": False,
            "diabetes mellitus": False,
            "systolic bp": 120,
            "coronary heart disease": False,
            "cerebrovascular disease": False,
            "peripheral arterial disease": False,
            "abdominal aortic aneurysm": False,
            "hf duration": 12,
            "hdl cholesterol": 50,
            "total cholesterol": 180,
            "egfr": 60,
            "hs-crp": 2.5,
            "antithrombotic": False,
        }
        score = smart(params)
        assert isinstance(score, Score)
        assert isinstance(score.score, float)
        assert 0 <= score.score <= 100
