"""Tests for the Region class and country."""

import cadicalc.country as mcountry
import cadicalc.patient as mpatient

"""Tests for the Region class and country functions."""


def test_country_to_region() -> None:
    """Test the country_to_region function."""
    country = mcountry.CountryName("Germany")
    region = mcountry.country_to_continent(country)
    assert region == "Europe"


def test_country_to_subregion() -> None:
    """Test the country_to_subregion function."""
    country = mcountry.CountryName("Germany")
    subregion = mcountry.country_to_region(country)
    assert subregion == "Western Europe"


def test_region_initialization() -> None:
    """Test initializing a Region object."""
    region = mpatient.Region("Europe")
    assert region.region == "Europe"
    assert region.as_toml() == "Europe"


def test_get_region() -> None:
    """Test the get_region static method."""
    country = mcountry.CountryName("Germany")
    region = mpatient.Region.get_region(country)
    assert region is not None
    assert region.region == "Western Europe"


def test_from_country_code() -> None:
    """Test the from_country_code static method."""
    country_code = mcountry.CountryCode("DE")
    region = mpatient.Region.from_country_code(country_code)
    assert region is not None
    assert region.region == "Western Europe"
