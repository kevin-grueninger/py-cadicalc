"""Store and handle country information."""

# restful api for counyry information https://unstats.un.org/unsd/methodology/m49/

import json
from typing import NewType

import pycountry_convert
from aenum import Enum, extend_enum

from . import resource, util

CountryName = NewType("CountryName", str)
CountryCode = NewType("CountryCode", str)
RegionName = NewType("RegionName", str)
SubregionName = NewType("SubregionName", str)
Continent = RegionName


class Subregion(Enum):  # type: ignore
    """Subregion names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    pass


class Region(Enum):  # type: ignore
    """Region names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    @staticmethod
    def get_region(region: "Country") -> "Region | None":
        """Return the region from country name."""
        return Region(country_to_region(region.value))

    @staticmethod
    def from_country_code(country_code: CountryCode) -> "Region | None":
        """Return the region from a country code."""
        name = pycountry_convert.country_alpha2_to_country_name(country_code)

        return Region.get_region(Country(name))

    def as_toml(self) -> str:
        """Return the region as a string for toml serialization."""
        return self.value

    def as_value_list(self) -> list[str]:
        """Return the region as a list for toml serialization."""
        return [self.vaue]

    @staticmethod
    def from_toml(value: str) -> "Region":
        """Return the region from a string."""
        return Region(value)  # TODO validate region name is in list of regions


class Country(Enum):  # type: ignore
    """Country according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    @staticmethod
    def country_to_continent(country: CountryName) -> Continent:
        """Convert a country name to its corresponding continent."""
        ...

    @staticmethod
    def country_to_region(country: CountryName) -> RegionName:
        """Convert a country name to its corresponding region name."""
        ...


def country_to_region(country: CountryName) -> RegionName:
    """Return the subregion of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
    ...


def country_to_continent(country: CountryName) -> Continent:
    """Return the region of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
    ...


def regions() -> list[RegionName]:
    """Return a list of all region names."""
    ...


def countries() -> list[CountryName]:
    """Return a list of all country names."""
    ...


def subregions() -> list[SubregionName]:
    """Return a list of all subregion names."""
    ...


def country_to_subregion(country: CountryName) -> SubregionName:
    """Convert a country name to its corresponding subregion name."""
    ...


with open("resources/countries/countries.json") as f:
    doc = json.load(f)

    # Extract region names
    _region_names: list[RegionName] = [RegionName(r) for r in doc["regions"].keys()]

    # Extract country names and create a map of country to region
    _country_names: list[CountryName] = []
    _country_to_continent: dict[CountryName, Continent] = {}
    _subregion_names: dict[RegionName, SubregionName] = {}
    _country_to_region: dict[CountryName, SubregionName] = {}
    _adjectives: dict[CountryName, str] = {}
    for region, _subregions in doc["regions"].items():
        _subregion_names[region] = _subregions
        for subregion in _subregions:
            for country in doc["countries"][region][subregion]["countries"]:
                _country_names.append(CountryName(country))
                _country_to_continent[country] = Continent(region)
                _country_to_region[country] = subregion
    for country, adjective in doc["adjectives"].items():
        _adjectives[CountryName(country)] = adjective
    # Store resources in ResourceManager
    rm = resource.ResourceManager.instance()

    rm.add_resource("region_names", resource.Resource(_region_names))
    rm.add_resource("country_names", resource.Resource(_country_names))
    rm.add_resource("adjectives", resource.Resource(_adjectives))

    def _f_regions() -> list[RegionName]:
        return _region_names

    regions = _f_regions

    def _f_countries() -> list[CountryName]:
        return _country_names

    countries = _f_countries

    def _f_subregions() -> list[SubregionName]:
        return util.flatten_dict_to_list(_subregion_names)

    subregions = _f_subregions

    def _f_country_to_region(country: CountryName) -> RegionName:
        return _country_to_continent[country]

    country_to_region = _f_country_to_region

    def _f_country_to_continent(country: CountryName) -> Continent:
        return _country_to_continent[country]

    country_to_continent = _f_country_to_continent

    Country.country_to_continent = country_to_continent
    Country.country_to_region = country_to_region

    def _f_country_to_subregion(country: CountryName) -> SubregionName:
        return _country_to_region[country]

    country_to_subregion = _f_country_to_subregion

    rm.add_resource("subregion_names", resource.Resource(_subregion_names))
    rm.add_resource("country_to_subregion", resource.Resource(_country_to_region))
    import enum

    _subregion_map = {
        region: [enum.Enum("Subregion", name.replace(" ", "_")) for name in subregions]
        for region, subregions in _subregion_names.items()
    }
    # extend_enum(Subregion, _subregion_map)
    for name in _region_names:
        extend_enum(Region, name, name)
    for name in _country_names:
        extend_enum(Country, name, name)
    for _, _subregions in _subregion_names.items():
        for subregion in _subregions:
            enum_name = subregion.replace(" ", "_")
            extend_enum(Subregion, enum_name, subregion)
            extend_enum(Region, enum_name, subregion)

