"""Store and handle country information."""

# restful api for counyry information https://unstats.un.org/unsd/methodology/m49/

import json
from enum import Enum
from typing import NewType


class SubregionNames(Enum):
    """Subregion names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    pass


class RegionNames(Enum):
    """Region names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    pass


class Country(Enum):
    """Country according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

    pass


with open("resources/countries/countries.json") as f:
    import cadicalc.resource as resource

    doc = json.load(f)

    # Extract region names
    region_names = list(doc["regions"].keys())

    # Extract country names and create a map of country to region
    country_names = []
    _country_to_continent = {}
    subregion_names = {}
    _country_to_region = {}

    for region, subregions in doc["regions"].items():
        subregion_names[region] = subregions
        for subregion in subregions:
            for country in doc["countries"][region][subregion]["countries"]:
                country_names.append(country)
                _country_to_continent[country] = region
                _country_to_region[country] = subregion

    # Store resources in ResourceManager
    rm: resource.ResourceManager = resource.ResourceManager.instance()

    rm.add_resource("region_names", region_names)
    rm.add_resource("country_names", country_names)
    rm.add_resource("country_to_region", _country_to_continent)
    rm.add_resource("subregion_names", subregion_names)
    rm.add_resource("country_to_subregion", _country_to_region)

    SubregionNames = {
        region: Enum(f"{region}Subregions", {name: name for name in subregion_names[region]})
        for region in subregion_names
    }
    RegionNames = Enum("RegionNames", {name: SubregionNames[name] for name in region_names})

    Country = Enum("Country", {name: name for name in country_names})


CountryName = NewType("CountryName", str)
CountryCode = NewType("CountryCode", str)


def country_to_continent(country: CountryName) -> str:
    """Return the region of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
    return rm.get_resource("country_to_region")[country]


def country_to_region(country: CountryName) -> str:
    """Return the subregion of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
    return rm.get_resource("country_to_subregion")[country]
