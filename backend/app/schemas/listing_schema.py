from pydantic import Field

from .car_schema import CarInput


class ListingInput(CarInput):
    listing_price_eur: float = Field(ge=0.01, le=999999999)
    city: str = Field(min_length=1, max_length=100)
    phone: str = Field(pattern=r"^\+?[0-9][0-9 -]{6,19}$")
    description: str = Field(min_length=1, max_length=2000)
