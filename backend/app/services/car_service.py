from ..database import first
from ..models.car_model import features
from ..schemas.car_schema import CarInput


def serialize_car(row):
    specs = row.pop("car_specs", None) or {}
    if isinstance(specs, list):
        specs = specs[0]
    return {**row, "equipment": [key for key in features if specs.get(key)]}


def create_car(s, data):
    fields = data.model_dump(include=set(CarInput.model_fields) - {"equipment"})
    key = s.table("cars").insert(fields).execute().data[0]["car_id"]
    try:
        s.table("car_specs").insert(
            {"car_id": key, **{k: k in data.equipment for k in features}}
        ).execute()
    except Exception:
        discard_car(s, key)
        raise
    return key


def discard_car(s, key):
    if first(s.table("listings").select("listing_id").eq("car_id", key)):
        return
    s.table("car_specs").delete().eq("car_id", key).execute()
    s.table("cars").delete().eq("car_id", key).execute()
