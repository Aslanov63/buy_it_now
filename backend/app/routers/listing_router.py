from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import ValidationError

from ..database import db
from ..schemas.listing_schema import ListingInput
from ..services import listing_service as service
from ..services.user_service import current

router = APIRouter()


@router.get("/cars")
def catalog(s=Depends(db)):
    return service.get_all(s)


@router.get("/mine")
def mine(login=Depends(current), s=Depends(db)):
    return service.get_all(s, login["user_id"])


@router.get("/cars/{id}")
def detail(id: int, s=Depends(db)):
    return service.view(s, id)


@router.get("/cars/{id}/phone")
def phone(id: int, s=Depends(db)):
    return service.get_listing(s, id)["phone"]


@router.get("/favorites")
def favorites(login=Depends(current), s=Depends(db)):
    return service.favorites(s, login["user_id"])


@router.post("/favorites/{id}")
def toggle(id: int, login=Depends(current), s=Depends(db)):
    return service.toggle(s, login["user_id"], id)


@router.post("/listings")
@router.put("/listings/{id}")
def publish(
    payload: str = Form(),
    photos: list[UploadFile] = File(default=[]),
    id: int | None = None,
    login=Depends(current),
    s=Depends(db),
):
    try:
        data = ListingInput.model_validate_json(payload)
    except ValidationError as e:
        error = e.errors()[0]
        raise HTTPException(422, " ".join(map(str, error["loc"])) + " " + error["msg"])
    return service.create_listing(s, login["user_id"], data, photos, id)


@router.post("/listings/{id}/sold")
def sold(id: int, login=Depends(current), s=Depends(db)):
    service.sold(s, login["user_id"], id)


@router.delete("/listings/{id}")
def delete(id: int, login=Depends(current), s=Depends(db)):
    service.delete_listing(s, service.get_listing(s, id, login["user_id"]))


@router.post("/cars/{id}/valuation")
def valuation(id: int, s=Depends(db)):
    return {"predicted_price_eur": service.valuation(s, id)}
