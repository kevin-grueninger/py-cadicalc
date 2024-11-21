"""Tests for the logic module including score calculation."""

from pytest import fixture, skip

from cadicalc.parameters import Parameters


def load(file: str) -> Parameters:
    """Load apatient.Parameters object from parametersfile."""
    raise NotImplementedError  # TODO implement load forpatient.Parameters


@fixture
def parameters_vasc() -> Parameters:
    """Return apatient.Parameters object for score calculation."""
    return load("tests/data/parameters_vasc.json")


@skip("Not Implemented")
def test_chads_vasc_low_risk(parameters_vasc: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a low risk patient."""
    pass


@skip("Not Implemented")
def test_chads_vasc_intermediate_risk(parameters_vasc: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for an intermediate risk patient."""
    pass


@skip("Not Implemented")
def test_chads_vasc_high_risk(parameters_vasc: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a high risk patient."""
    pass


@skip("Not Implemented")
def test_chads_vasc_age_75(parameters_vasc: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a patient aged 75."""
    pass


@skip("Not Implemented")
def test_chads_vasc_age_65_74(parameters_vasc: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a patient aged 65-74."""
    pass


@skip("Not Implemented")
def test_chads_vasc_female(parameters_vasc: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation."""
    pass
