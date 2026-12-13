from fastapi import APIRouter, Depends

from ..database import db, demo
from ..models.car_model import features
from ..schemas.car_schema import CarInput
from ..services.prediction_service import predict
from ..services.user_service import current

router = APIRouter()


@router.get("/cars/options")
def options(s=Depends(db)):
    rates = {"EUR": 1}
    r = s.one(
        "SELECT cof_usd,cof_azn,cof_gbp,cof_pln FROM currency_rate ORDER BY updated_at DESC LIMIT 1"
    )
    if r:
        rates.update(
            {k.upper(): float(r["cof_" + k]) for k in ("usd", "azn", "gbp", "pln")}
        )
    return dict(
        features=features,
        rates=rates,
        demo=demo,
        fields=CarInput.model_json_schema()["properties"],
    )


@router.post("/cars/predict-price")
def estimate(data: CarInput, session=Depends(current)):
    return {"predicted_price_eur": predict(data)}
