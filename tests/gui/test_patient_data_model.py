"""Tests for GUI classes."""

from datetime import date
from enum import Enum
from typing import Generator
from unittest.mock import MagicMock, Mock, patch

import pytest
from PySide6.QtCore import QModelIndex, Qt

from cadicalc.country import Region
from cadicalc.gui import PatientDataModel
from cadicalc.patient.medical_data.demographics import Dob
from cadicalc.translate import Language


class TestEnum(Enum):
    """Test enum for testing."""

    A = "a"
    B = "b"
    C = "c"


@pytest.fixture(autouse=True)
def setup_config() -> Generator[MagicMock, None, None]:
    """Set up the config file."""
    config = MagicMock()
    config.language = Language.English

    # Create a mock for the ResourceManager instance
    rm_mock = MagicMock()
    rm_mock.__enter__.return_value.__getitem__.return_value = config

    with patch("cadicalc.resource.ResourceManager.instance", return_value=rm_mock):
        yield config


class TestPatientDataModel:
    """Tests for the PatientDataModel class."""

    @pytest.fixture
    def mock_parameters(self) -> Generator[MagicMock, None, None]:
        """Create mock Parameters."""
        parameters = MagicMock()
        param_dict = {
            "age": 30,
            "region": Region.Europe,
            "test_enum": TestEnum.A,
            "test_float": 1.5,
            "test_int": 42,
            "test_str": "test",
        }
        param_dict.update({"__dataclass_fields__": {key: MagicMock() for key in param_dict.keys()}})
        parameters.__dict__ = param_dict

        # Mock the __dataclass_fields__ attribute

        with patch(
            "cadicalc.parameters.Parameters.__dataclass_fields__",
            {key: MagicMock() for key in param_dict.keys()},
        ):
            yield parameters

    @pytest.fixture
    def model(self) -> PatientDataModel:
        """Create a PatientDataModel instance."""
        return PatientDataModel()

    @pytest.fixture
    def patient(self, mock_parameters: Mock) -> Mock:
        """Create a mocked test patient."""
        patient = Mock()
        patient.__dict__ = {
            "parameters": mock_parameters,
            "name": "Test Patient",
            "date_of_birth": Dob(date(1990, 1, 1)),
            "age": Mock(return_value=30),
        }
        # Add __dataclass_fields__ to the mock object to simulate a dataclass
        patient.__dict__.update({"__dataclass_fields__": patient.__dict__.keys()})

        return patient

    @pytest.fixture
    def model_with_patient(self, model: PatientDataModel, patient: Mock) -> PatientDataModel:
        """Create a PatientDataModel instance with a patient."""
        model.load_patient(patient)
        return model

    def test_data_invalid_index(self, model_with_patient: PatientDataModel) -> None:
        """Test data method with invalid index."""
        invalid_index = QModelIndex()
        assert model_with_patient.data(invalid_index) is None

    def test_data_name_role(self, model_with_patient: PatientDataModel) -> None:
        """Test data method with NameRole."""
        valid_index = model_with_patient.index(0, 0)
        # patch the translation system
        with patch("cadicalc.translate.translate_by_key", lambda x: x):
            result = model_with_patient.data(valid_index, model_with_patient.NameRole)
            assert isinstance(result, str)
            # The actual string will depend on the translation system

    def test_data_value_role_no_patient(self, model: PatientDataModel) -> None:
        """Test data method with ValueRole when no patient is loaded."""
        valid_index = model.index(0, 0)
        assert model.data(valid_index, model.ValueRole) is None

    def test_data_value_role_with_patient(self, model_with_patient: PatientDataModel) -> None:
        """Test data method with ValueRole."""
        valid_index = model_with_patient.index(0, 0)
        result = model_with_patient.data(valid_index, model_with_patient.ValueRole)
        assert isinstance(result, dict)
        assert "qt_type" in result
        assert "value" in result

    def test_data_type_role_no_patient(self, model: PatientDataModel) -> None:
        """Test data method with TypeRole when no patient is loaded."""
        valid_index = model.index(0, 0)
        assert model.data(valid_index, model.TypeRole) is None

    def test_data_type_role_with_patient(self, model_with_patient: PatientDataModel) -> None:
        """Test data method with TypeRole."""
        valid_index = model_with_patient.index(0, 0)
        result = model_with_patient.data(valid_index, model_with_patient.TypeRole)
        assert isinstance(result, str)

    def test_data_invalid_role(self, model_with_patient: PatientDataModel) -> None:
        """Test data method with invalid role."""
        valid_index = model_with_patient.index(0, 0)
        invalid_role = Qt.ItemDataRole.UserRole + 999
        assert model_with_patient.data(valid_index, invalid_role) is None
