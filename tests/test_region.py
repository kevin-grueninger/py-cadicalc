"""Tests for the Region class and country."""

from cadicalc.country import (
    CountryCode,
    CountryName,
    country_to_continent,
    country_to_region,
)
from cadicalc.file import Region

"""Tests for the Region class and country functions."""


def test_country_to_region() -> None:
    """Test the country_to_region function."""
    country = CountryName("Germany")
    region = country_to_continent(country)
    assert region == "Europe"


def test_country_to_subregion() -> None:
    """Test the country_to_subregion function."""
    country = CountryName("Germany")
    subregion = country_to_region(country)
    assert subregion == "Western Europe"


def test_region_initialization() -> None:
    """Test initializing a Region object."""
    region = Region("Europe")
    assert region.region == "Europe"
    assert region.toml_data["region"] == "Europe"


def test_region_str() -> None:
    """Test the __str__ method of the Region class."""
    region = Region("Europe")
    assert str(region) == "region = Europe"


def test_get_region() -> None:
    """Test the get_region static method."""
    country = CountryName("Germany")
    region = Region.get_region(country)
    assert region is not None
    assert region.region == "Western Europe"


def test_from_country_code() -> None:
    """Test the from_country_code static method."""
    country_code = CountryCode("DE")
    region = Region.from_country_code(country_code)
    assert region is not None
    assert region.region == "Western Europe"
