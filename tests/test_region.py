"""Tests for the Region class and country."""

"""Tests for the Region class and country functions."""


def test_country_to_region() -> None:
    """Test the country_to_region function."""
    from cadicalc.country import CountryName

    country = CountryName("Germany")
    region = country.country_to_continent(country)
    assert region == "Europe"


def test_country_to_subregion() -> None:
    """Test the country_to_subregion function."""
    from cadicalc.country import CountryName

    country = CountryName("Germany")
    subregion = country.country_to_region(country)
    assert subregion == "Western Europe"


def test_region_initialization() -> None:
    """Test initializing a Region object."""
    from cadicalc.patient import Region

    region = Region("Europe")
    assert region.region == "Europe"
    assert region.as_toml() == "Europe"


def test_get_region() -> None:
    """Test the get_region static method."""
    from cadicalc.country import CountryName
    from cadicalc.patient import Region

    country = CountryName("Germany")
    region = Region.get_region(country)
    assert region is not None
    assert region.region == "Western Europe"


def test_from_country_code() -> None:
    """Test the from_country_code static method."""
    from cadicalc.country import CountryCode
    from cadicalc.patient import Region

    country_code = CountryCode("DE")
    region = Region.from_country_code(country_code)
    assert region is not None
    assert region.region == "Western Europe"
