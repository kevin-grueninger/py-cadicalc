"""Tests for the PatientDataModel class."""

import pytest
from PySide6.QtCore import QModelIndex, Qt

from cadicalc.gui.table import PatientDataModel


@pytest.fixture
def model() -> PatientDataModel:
    """Return an instance of the PatientDataModel."""
    return PatientDataModel()


def test_initial_row_count(model: PatientDataModel) -> None:
    """Test that the model has no rows initially."""
    assert model.rowCount() == 0


def test_data_invalid_index(model: PatientDataModel) -> None:
    """Test that data() returns None for an invalid index."""
    index = QModelIndex()
    assert model.data(index, model.NameRole) is None
    assert model.data(index, model.ValueRole) is None


def test_data_invalid_role(model: PatientDataModel) -> None:
    """Test that data() returns None for an invalid role."""
    index = model.index(0, 0)
    invalid_role = Qt.ItemDataRole.UserRole
    assert model.data(index, invalid_role) is None


def test_add_patient(model: PatientDataModel) -> None:
    """Test that a patient can be added to the model."""
    # TODO implement test for adding a patient to the model
    ...
