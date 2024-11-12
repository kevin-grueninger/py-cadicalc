"""Tests for the country module."""

import random

import pytest

from cadicalc.country import CountryName, country_to_region, country_to_subregion


def test_country_to_subregion_germany() -> None:
    """Test country_to_subregion function with Germany."""
    country = CountryName("Germany")
    subregion = country_to_subregion(country)
    assert subregion == "Western Europe"


def test_country_to_subregion_france() -> None:
    """Test country_to_subregion function with France."""
    country = CountryName("France")
    subregion = country_to_subregion(country)
    assert subregion == "Western Europe"


def test_country_to_subregion_usa() -> None:
    """Test country_to_subregion function with USA."""
    country = CountryName("United States of America")
    subregion = country_to_subregion(country)
    assert subregion == "Northern America"


def test_country_to_subregion_invalid() -> None:
    """Test country_to_subregion function with an invalid country."""
    country = CountryName("Atlantis")
    with pytest.raises(KeyError):
        country_to_subregion(country)


def test_country_to_region_germany() -> None:
    """Test country_to_region function with Germany."""
    country = CountryName("Germany")
    region = country_to_region(country)
    assert region == "Europe"


def test_country_to_region_france() -> None:
    """Test country_to_region function with France."""
    country = CountryName("France")
    region = country_to_region(country)
    assert region == "Europe"


def test_country_to_region_usa() -> None:
    """Test country_to_region function with USA."""
    country = CountryName("United States of America")
    region = country_to_region(country)
    assert region == "Americas"


def test_country_to_region_invalid() -> None:
    """Test country_to_region function with an invalid country."""
    country = CountryName("Atlantis")
    with pytest.raises(KeyError):
        country_to_region(country)


@pytest.mark.parametrize(
    "country_name, expected_subregion",
    [
        ("Germany", "Western Europe"),
        ("France", "Western Europe"),
        ("United States of America", "Northern America"),
        ("Brazil", "South America"),
        ("China", "Eastern Asia"),
        ("Australia", "Australia and New Zealand"),
    ],
)
def test_country_to_subregion(country_name: str, expected_subregion: str) -> None:
    """Test country_to_subregion function with various countries."""
    country = CountryName(country_name)
    subregion = country_to_subregion(country)
    assert subregion == expected_subregion


countries_and_regions = [
    ("Germany", "Europe"),
    ("France", "Europe"),
    ("United States of America", "Americas"),
    ("Brazil", "Americas"),
    ("China", "Asia"),
    ("Australia", "Oceania"),
    ("Russian Federation", "Europe"),
    ("India", "Asia"),
    ("Japan", "Asia"),
    ("Mexico", "Americas"),
    ("Canada", "Americas"),
    ("South Africa", "Africa"),
    ("Nigeria", "Africa"),
    ("Egypt", "Africa"),
    ("Kenya", "Africa"),
    ("Saudi Arabia", "Asia"),
]

random_countries = random.sample(countries_and_regions, 5)

@pytest.mark.parametrize("country_name, expected_region", random_countries)
def test_country_to_region(country_name: str, expected_region: str) -> None:
    """Test country_to_region function with various countries."""
    country = CountryName(country_name)
    region = country_to_region(country)
    assert region == expected_region


def test_region_initialization() -> None:
    """Test initializing a Region object."""
    from cadicalc.country import Region

    region = Region("Europe")
    assert region.region_name == "Europe"
    assert region.as_toml() == "Europe"

def test_region_from_country_code() -> None:
    """Test the from_country_code static method."""
    from cadicalc.country import CountryCode, Region

    country_code = CountryCode("DE")
    region = Region.from_country_code(country_code)
    assert region is not None
    assert region.value == "Europe"
