from pydantic import Field, field_validator

from ..models.car_model import features

from .car_schema import CarInput


class ListingInput(CarInput):
    listing_price_eur: float = Field(ge=0.01, le=999999999)
    city: str = Field(min_length=1, max_length=100)
    phone: str = Field(pattern=r"^\+?[0-9][0-9 -]{6,19}$")
    description: str = Field(min_length=1, max_length=2000)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if not 7 <= sum(c.isdigit() for c in value) <= 15:
            raise ValueError("Enter a phone number with 7–15 digits")
        return value

    @field_validator("city", "base_color")
    @classmethod
    def validate_label(cls, value):
        if not any(c.isalpha() for c in value):
            raise ValueError("Include at least one letter")
        return value

    @field_validator("equipment")
    @classmethod
    def validate_equipment(cls, value):
        if not set(value).issubset(features):
            raise ValueError("Unknown equipment")
        return value
