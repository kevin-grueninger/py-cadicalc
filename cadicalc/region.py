from dataclasses import dataclass

import pycountry_convert

from . import country


@dataclass
class Region:
    """Region of the patient."""

    region_name: str

    @staticmethod
    def get_region(region: country.Country) -> "Region | None":
        """Return the region from country name."""
        return Region(country.country_to_region(region.value))

    @staticmethod
    def from_country_code(country_code: country.CountryCode) -> "Region | None":
        """Return the region from a country code."""
        name = pycountry_convert.country_alpha2_to_country_name(country_code)
        return Region.get_region(name)

    def as_toml(self) -> str:
        """Return the region as a string for toml serialization."""
        return self.region_name

    def as_value_list(self) -> list[str]:
        """Return the region as a list for toml serialization."""
        return [self.region_name]

    @staticmethod
    def from_toml(value: str) -> "Region":
        """Return the region from a string."""
        return Region(region_name=value)  # TODO validate region name is in list of regions
