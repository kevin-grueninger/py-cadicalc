"""Store and handle country information."""

# restful api for counyry information https://unstats.un.org/unsd/methodology/m49/

import json
from enum import Enum
from typing import NewType

import cadicalc.resource as resource
import cadicalc.util as util

CountryName = NewType("CountryName", str)
CountryCode = NewType("CountryCode", str)
RegionName = NewType("RegionName", str)
SubregionName = NewType("SubregionName", str)
Continent = RegionName


class Subregion(Enum):
    """Subregion names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    pass


class Region(Enum):
    """Region names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    pass


class Country(Enum):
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
    import cadicalc.resource as resource

    doc = json.load(f)

    # Extract region names
    _region_names: list[RegionName] = [RegionName(r) for r in doc["regions"].keys()]

    # Extract country names and create a map of country to region
    _country_names: list[CountryName] = []
    _country_to_continent: dict[CountryName, Continent] = {}
    _subregion_names: dict[RegionName, SubregionName] = {}
    _country_to_region: dict[CountryName, SubregionName] = {}

    for region, _subregions in doc["regions"].items():
        _subregion_names[region] = _subregions
        for subregion in _subregions:
            for country in doc["countries"][region][subregion]["countries"]:
                _country_names.append(CountryName(country))
                _country_to_continent[country] = Continent(region)
                _country_to_region[country] = subregion

    # Store resources in ResourceManager
    rm: resource.ResourceManager = resource.ResourceManager.instance()

    rm.add_resource("region_names", resource.Resource(_region_names))
    rm.add_resource("country_names", resource.Resource(_country_names))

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

    _subregion_map = {
        region: Enum(region, {name: name for name in _subregion_names[region]})
        for region in _subregion_names
    }
    Enum("Subregion", _subregion_map)
    Enum("Region", {name: name for name in _region_names})
    Enum("Country", {name: name for name in _country_names})

    SubregionNames = {
        region: Enum(f"{region}Subregions", {name: name for name in _subregion_names[region]})
        for region in _subregion_names
    }
    RegionNames = Enum("RegionNames", {name: SubregionNames[name] for name in _region_names})
