from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CarInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, allow_inf_nan=False)
    brand_name: str = Field(min_length=1, max_length=50)
    model_name: str = Field(min_length=1, max_length=60)
    production_year: int = Field(ge=1887, le=date.today().year + 1)
    mileage: int = Field(ge=0, le=2000000)
    engine_volume: float = Field(ge=0, le=13)
    number_of_gears: int = Field(ge=1, le=10)
    base_color: str = Field(min_length=1, max_length=40)
    drivetrain: Literal["fwd", "rwd", "awd", "4wd"]
    transmission: Literal[
        "manual", "automatic", "robot", "sequential", "cvt", "single_speed"
    ]
    fuel_type: Literal["petrol", "diesel", "electric", "gas", "hybrid"]
    base_type: Literal[
        "sedan",
        "suv",
        "hatchback",
        "wagon",
        "van",
        "commercial_van",
        "coupe",
        "convertible",
        "pickup",
    ]
    status: Literal["brand_new", "used", "damaged", "for_parts"]
    equipment: list[str] = []
