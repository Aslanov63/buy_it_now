import logging
import math
import os

import httpx


def predict(d):
    url = os.getenv("PREDICT_URL") or os.getenv("ML_URL") or "https://latviacarpricepredictor.onrender.com/predict"
    if not url or not os.getenv("ML_ACCESS_CODE"):
        logging.warning("Prediction disabled: check PREDICT_URL and ML_ACCESS_CODE")
        return None
    from datetime import date

    payload = dict(
        brand=d.brand_name,
        model=d.model_name,
        engine_volume=d.engine_volume,
        fuel="gasoline" if d.fuel_type == "petrol" else d.fuel_type,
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
        result = httpx.post(url, json=payload, timeout=httpx.Timeout(90, connect=8)).raise_for_status().json()
        if not isinstance(result, dict) or result.get("currency", "EUR") != "EUR":
            return None
        price = float(result[os.getenv("ML_PRICE_FIELD", "predicted_price")])
        if math.isfinite(price) and 0.01 <= price <= 999999999:
            return round(price, 2)
        logging.warning("Prediction is outside the supported price range.")
    except httpx.HTTPStatusError as exc:
        logging.warning("Prediction server returned HTTP %s", exc.response.status_code)
    except httpx.RequestError:
        logging.warning("Cannot reach prediction server. Check PREDICT_URL and start the ML API.")
    except (ValueError, TypeError, KeyError):
        logging.warning("Invalid prediction response. Check ML_PRICE_FIELD.")
        return None
