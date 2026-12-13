features = "abs tcs airbag park_sensors rear_camera alarm ac cruise_control climate_control heated_seats leather_seats xenon_lights intelligent_lights multimedia car_play alloy_wheels sunroof air_suspension navigation adaptive_cruise keyless service_book tow_bar led_lights".split()

CREATE_CAR = """INSERT INTO cars
(brand_name, model_name, production_year, base_type, status, base_color, mileage,
fuel_type, transmission, drivetrain, engine_volume, number_of_gears)
VALUES (?,?,?,?,?,?,?,?,?,?,?,?) RETURNING car_id"""
# Identifiers come only from the fixed equipment list above.
CREATE_SPECS = (
    "INSERT INTO car_specs (car_id,"
    + ",".join(features)
    + ") VALUES (?"
    + ",?" * len(features)
    + ")"
)
