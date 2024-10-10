"""Tests for the country module."""

import pytest

from cadicalc.country import CountryName, country_to_region


def test_country_to_region_germany() -> None:
    """Test country_to_region function with Germany."""
    country = CountryName("Germany")
    subregion = country_to_region(country)
    assert subregion == "Western Europe"


def test_country_to_region_france() -> None:
    """Test country_to_region function with France."""
    country = CountryName("France")
    subregion = country_to_region(country)
    assert subregion == "Western Europe"


def test_country_to_region_usa() -> None:
    """Test country_to_region function with USA."""
    country = CountryName("United States of America")
    subregion = country_to_region(country)
    assert subregion == "Northern America"


def test_country_to_region_invalid() -> None:
    """Test country_to_region function with an invalid country."""
    country = CountryName("Atlantis")
    with pytest.raises(KeyError):
        country_to_region(country)
