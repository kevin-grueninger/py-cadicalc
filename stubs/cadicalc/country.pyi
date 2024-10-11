import cadicalc.resource as resource
from _typeshed import Incomplete
from enum import Enum

class SubregionNames(Enum):
    """Subregion names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """
class RegionNames(Enum):
    """Region names according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """
class Country(Enum):
    """Country according to https://unstats.un.org/unsd/methodology/m49/overview/.

    This type gets generated from the countries.json file in the next part.
    """

doc: Incomplete
region_names: Incomplete
country_names: Incomplete
subregion_names: Incomplete
rm: resource.ResourceManager
CountryName: Incomplete
CountryCode: Incomplete

def country_to_continent(country: CountryName) -> str:
    """Return the region of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
def country_to_region(country: CountryName) -> str:
    """Return the subregion of a country.

    Note that the UN definition of region and subregion differs from what is used here.
    """
