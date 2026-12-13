from ..models.car_model import CREATE_CAR, CREATE_SPECS, features


def create_car(s, d):
    car_id = s.one(
        CREATE_CAR,
        (
            d.brand_name,
            d.model_name,
            d.production_year,
            d.base_type,
            d.status,
            d.base_color,
            d.mileage,
            d.fuel_type,
            d.transmission,
            d.drivetrain,
            d.engine_volume,
            d.number_of_gears,
        ),
    )["car_id"]
    s.execute(CREATE_SPECS, (car_id, *(key in d.equipment for key in features)))
    return car_id
