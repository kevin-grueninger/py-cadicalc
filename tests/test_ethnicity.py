"""Test module for verifying the functionality of the Ethnicity class and its methods.

This module contains tests to ensure that the Ethnicity class correctly handles
ethnicity data and can convert it to different formats, such as TOML.

"""

import pytest

from cadicalc.medical_data import Ethnicity


def test_ethnicity_from_toml_valid():
    # Assuming "Asian" is a valid ethnicity in the ethnicities.txt file
    assert Ethnicity.from_toml("Asian") == Ethnicity.Asian  # type: ignore


def test_ethnicity_from_toml_invalid():
    with pytest.raises(ValueError):
        Ethnicity.from_toml("InvalidEthnicity")


def test_ethnicity_as_toml():
    # Assuming "Asian" is a valid ethnicity in the ethnicities.txt file
    ethnicity = Ethnicity.Asian  # type: ignore
    assert ethnicity.as_toml() == "Asian"
