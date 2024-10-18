import cadicalc.resource as resource
from _typeshed import Incomplete
from enum import Enum

CountryName: Incomplete
CountryCode: Incomplete
RegionName: Incomplete
SubregionName: Incomplete
Continent = RegionName

class Subregion(Enum):
    """Subregion names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """
class Region(Enum):
    """Region names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

class Country(Enum):
    """Country according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """
    @staticmethod
    def country_to_continent(country: CountryName) -> Continent:
        """Convert a country name to its corresponding continent."""
    @staticmethod
    def country_to_region(country: CountryName) -> RegionName:
        """Convert a country name to its corresponding region name."""

def country_to_region(country: CountryName) -> RegionName:
    """Return the subregion of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
def country_to_continent(country: CountryName) -> Continent:
    """Return the region of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
def regions() -> list[RegionName]:
    """Return a list of all region names."""
def countries() -> list[CountryName]:
    """Return a list of all country names."""
def subregions() -> list[SubregionName]:
    """Return a list of all subregion names."""
def country_to_subregion(country: CountryName) -> SubregionName:
    """Convert a country name to its corresponding subregion name."""

doc: Incomplete
rm: resource.ResourceManager
regions: Incomplete
countries: Incomplete
subregions: Incomplete
country_to_region: Incomplete
country_to_continent: Incomplete
country_to_subregion = country_to_subregion
SubregionNames: Incomplete
RegionNames: Incomplete
