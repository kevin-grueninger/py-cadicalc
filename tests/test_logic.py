"""Tests for the logic module including score calculation."""

from pytest import fixture

import cadicalc.parameters as parameters


def load(file: str) -> parameters.Parameters:
    """Load apatient.Parameters object from parametersfile."""
    raise NotImplementedError  # TODO implement load forpatient.Parameters


@fixture
def parameters_vasc() -> parameters.Parameters:
    """Return apatient.Parameters object for score calculation."""
    return load("tests/data/parameters_vasc.json")


def test_chads_vasc_low_risk(parameters: parameters.Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a low risk patient."""
    pass


def test_chads_vasc_intermediate_risk(parameters: parameters.Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for an intermediate risk patient."""
    pass


def test_chads_vasc_high_risk(parameters: parameters.Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a high risk patient."""
    pass


def test_chads_vasc_age_75(parameters: parameters.Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a patient aged 75."""
    pass


def test_chads_vasc_age_65_74(parameters: parameters.Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a patient aged 65-74."""
    pass


def test_chads_vasc_female(parameters: parameters.Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation."""
    pass
