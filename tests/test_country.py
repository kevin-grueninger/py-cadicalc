"""Tests for the country module."""

import pytest


def test_country_to_region_germany() -> None:
    """Test country_to_region function with Germany."""
    from cadicalc.country import CountryName, country_to_region

    country = CountryName("Germany")
    subregion = country_to_region(country)
    assert subregion == "Western Europe"


def test_country_to_region_france() -> None:
    """Test country_to_region function with France."""
    from cadicalc.country import CountryName, country_to_region

    country = CountryName("France")
    subregion = country_to_region(country)
    assert subregion == "Western Europe"


def test_country_to_region_usa() -> None:
    """Test country_to_region function with USA."""
    from cadicalc.country import CountryName, country_to_region

    country = CountryName("United States of America")
    subregion = country_to_region(country)
    assert subregion == "Northern America"


def test_country_to_region_invalid() -> None:
    """Test country_to_region function with an invalid country."""
    from cadicalc.country import CountryName, country_to_region

    country = CountryName("Atlantis")
    with pytest.raises(KeyError):
        country_to_region(country)
