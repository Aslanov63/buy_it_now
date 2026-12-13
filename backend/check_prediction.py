"""Test the configured ML server without reading or changing Supabase."""
from pathlib import Path

from dotenv import load_dotenv

from app.schemas.car_schema import CarInput
from app.services.prediction_service import predict

if __name__ == "__main__":
    load_dotenv(Path(__file__).with_name(".env"))
    example = CarInput(
        brand_name="mercedes", model_name="E350", production_year=2012,
        engine_volume=3, mileage=260000, fuel_type="diesel", drivetrain="rwd",
        transmission="automatic", number_of_gears=7, base_type="wagon",
        status="used", base_color="Black", equipment=["leather_seats", "climate_control"],
    )
    price = predict(example)
    if price is None:
        raise SystemExit("No estimate. Check the ML server and backend/.env.")
    print(f"Test estimate: EUR {price:.2f}")
