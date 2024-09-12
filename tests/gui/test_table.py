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


def test_add_row(model: PatientDataModel) -> None:
    """Test that a row can be added to the model."""
    model.add_row("John Doe", "12345")
    assert model.rowCount() == 1
    index = model.index(0, 0)
    assert model.data(index, model.NameRole) == "John Doe"
    assert model.data(index, model.ValueRole) == "12345"


def test_clear_rows(model: PatientDataModel) -> None:
    """Test that all rows can be cleared from the model."""
    model.add_row("John Doe", "12345")
    model.add_row("Jane Doe", "67890")
    assert model.rowCount() == 2
    model.clear_rows()
    assert model.rowCount() == 0


def test_data_invalid_index(model: PatientDataModel) -> None:
    """Test that data() returns None for an invalid index."""
    index = QModelIndex()
    assert model.data(index, model.NameRole) is None
    assert model.data(index, model.ValueRole) is None


def test_data_invalid_role(model: PatientDataModel) -> None:
    """Test that data() returns None for an invalid role."""
    index = model.index(0, 0)
    invalid_role = Qt.UserRole
    assert model.data(index, invalid_role) is None
