import math
import os

import httpx


def predict(d):
    url = os.getenv("PREDICT_URL") or os.getenv("ML_URL")
    if not url or not os.getenv("ML_ACCESS_CODE"):
        return None
    from datetime import date

    payload = dict(
        brand=d.brand_name.lower(),
        model=d.model_name,
        engine_volume=d.engine_volume,
        fuel=d.fuel_type,
        awd=int(d.drivetrain in ("awd", "4wd")),
        year=d.production_year,
        mileage=d.mileage,
        transmission=d.transmission,
        body_type="universal" if d.base_type == "wagon" else d.base_type,
        age=max(0, date.today().year - d.production_year),
        gears=d.number_of_gears,
        access_code=os.environ["ML_ACCESS_CODE"],
    )
    mapping = dict(
        leather="leather_seats",
        climate="climate_control",
        xenon="xenon_lights",
        led="led_lights",
    )
    for k in "leather sunroof air_suspension climate navigation rear_camera adaptive_cruise keyless service_book tow_bar alloy_wheels xenon led".split():
        payload[k] = int(mapping.get(k, k) in d.equipment)
    try:
        result = httpx.post(url, json=payload, timeout=4).raise_for_status().json()
        price = float(result[os.getenv("ML_PRICE_FIELD", "predicted_price")])
        if math.isfinite(price) and 0.01 <= price <= 999999999:
            return round(price, 2)
    except (httpx.HTTPError, ValueError, TypeError, KeyError):
        return None
