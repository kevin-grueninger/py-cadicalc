"""Tests for the country module."""

import pytest

import cadicalc.country


def test_country_to_region_germany() -> None:
    """Test country_to_region function with Germany."""
    country = cadicalc.country.CountryName("Germany")
    subregion = cadicalc.country.country_to_region(country)
    assert subregion == "Western Europe"


def test_country_to_region_france() -> None:
    """Test country_to_region function with France."""
    country = cadicalc.country.CountryName("France")
    subregion = cadicalc.country.country_to_region(country)
    assert subregion == "Western Europe"


def test_country_to_region_usa() -> None:
    """Test country_to_region function with USA."""
    country = cadicalc.country.CountryName("United States of America")
    subregion = cadicalc.country.country_to_region(country)
    assert subregion == "Northern America"


def test_country_to_region_invalid() -> None:
    """Test country_to_region function with an invalid country."""
    country = cadicalc.country.CountryName("Atlantis")
    with pytest.raises(KeyError):
        cadicalc.country.country_to_region(country)
