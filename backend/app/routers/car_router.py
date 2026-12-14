from fastapi import APIRouter, Depends

from ..database import db, first
from ..models.car_model import features, vehicles
from ..schemas.car_schema import CarInput
from ..services.prediction_service import predict
from ..services.user_service import current

router = APIRouter()


@router.get("/cars/options")
def options(s=Depends(db)):
    rates = {"EUR": 1}
    r = first(
        s.table("currency_rate")
        .select("cof_usd,cof_azn,cof_gbp,cof_pln")
        .order("updated_at", desc=True)
    )
    if r:
        rates.update(
            {k.upper(): float(r["cof_" + k]) for k in ("usd", "azn", "gbp", "pln")}
        )
    return dict(
        features=features,
        vehicles=vehicles,
        rates=rates,
        fields=CarInput.model_json_schema()["properties"],
    )


@router.post("/cars/predict-price")
def estimate(data: CarInput, session=Depends(current)):
    return {"predicted_price_eur": predict(data)}
