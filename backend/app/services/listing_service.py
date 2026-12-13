from datetime import datetime, timezone

from fastapi import HTTPException

from ..database import local
from ..models import listing_model as sql
from ..models.car_model import features
from .car_service import create_car
from .image_service import link, remove, store
from .prediction_service import predict


def get_listing(s, id, owner=None):
    if owner is None:
        row = s.one(
            "SELECT listing_id,phone FROM listings WHERE listing_id=? AND listing_status IN ('active','sold')",
            (id,),
        )
    else:
        lock = "" if local else " FOR UPDATE"
        row = s.one(
            "SELECT listing_id,car_id FROM listings WHERE listing_id=? AND user_id=?"
            + lock,
            (id, owner),
        )
    if not row:
        raise HTTPException(404, "Listing unavailable")
    return row


def get_all(s, owner=None, id=None):
    condition, params = "l.listing_status='active'", ()
    if owner is not None:
        condition, params = "l.user_id=?", (owner,)
    elif id is not None:
        condition, params = (
            "l.listing_id=? AND l.listing_status IN ('active','sold')",
            (id,),
        )
    query = sql.SELECT_LISTINGS.format(
        equipment=",".join("f." + k for k in features),
        private=",l.phone" if owner is not None else "",
        condition=condition,
    )
    result = {}
    for row in s.execute(query, params):
        key = row["listing_id"]
        path = row.pop("storage_path")
        thumb = row.pop("thumbnail_path")
        if key not in result:
            row["equipment"] = [k for k in features if row.pop(k)]
            row.update(images=[], thumbnail=link(thumb or path) if path else None)
            result[key] = row
        if path:
            result[key]["images"].append(link(path))
    return list(result.values())


def view(s, id):
    if not s.execute(
        "UPDATE listings SET views_count=views_count+1 WHERE listing_id=? AND listing_status IN ('active','sold')",
        (id,),
    ).rowcount:
        raise HTTPException(404, "Listing unavailable")
    result = get_all(s, id=id)[0]
    s.commit()
    return result


def clear_images(s, id):
    rows = s.execute(
        "DELETE FROM listing_images WHERE listing_id=? RETURNING storage_path,thumbnail_path",
        (id,),
    )
    return [path for row in rows for path in row.values()]


def discard_car(s, id):
    if not s.one("SELECT 1 FROM listings WHERE car_id=? LIMIT 1", (id,)):
        s.execute("DELETE FROM car_specs WHERE car_id=?", (id,))
        s.execute("DELETE FROM cars WHERE car_id=?", (id,))


def create_listing(s, uid, data, files, id=None):
    if len(files) > 15 or (id is None and not files):
        raise HTTPException(422, "Choose 1–15 photos")
    old = get_listing(s, id, uid) if id is not None else None
    price = predict(data)
    values = (
        create_car(s, data),
        data.city,
        data.listing_price_eur,
        data.phone,
        data.description,
        price,
        datetime.now(timezone.utc) if price else None,
        uid,
    )
    if old:
        s.execute(sql.UPDATE, (*values, id))
        discard_car(s, old["car_id"])
    else:
        id = s.one(sql.CREATE, values)["listing_id"]
    obsolete = clear_images(s, id) if old and files else []
    created = []
    try:
        for i, file in enumerate(files):
            full, thumb = store(file, id, created)
            s.execute(sql.ADD_IMAGE, (id, i, i == 0, full, thumb))
        s.commit()
    except Exception:
        s.rollback()
        remove(created)
        raise
    remove(obsolete)
    return id


def delete_listing(s, row):
    id = row["listing_id"]
    obsolete = clear_images(s, id)
    s.execute("DELETE FROM favorites WHERE listing_id=?", (id,))
    s.execute("DELETE FROM listings WHERE listing_id=?", (id,))
    discard_car(s, row["car_id"])
    s.commit()
    remove(obsolete)


def favorites(s, uid):
    return [
        r["listing_id"]
        for r in s.execute("SELECT listing_id FROM favorites WHERE user_id=?", (uid,))
    ]


def toggle(s, uid, id):
    get_listing(s, id)
    if not s.execute(
        "DELETE FROM favorites WHERE user_id=? AND listing_id=?", (uid, id)
    ).rowcount:
        s.execute(
            "INSERT INTO favorites(user_id,listing_id) VALUES (?,?) ON CONFLICT DO NOTHING",
            (uid, id),
        )
    s.commit()
    return favorites(s, uid)


def sold(s, uid, id):
    if not s.execute(
        "UPDATE listings SET listing_status='sold' WHERE listing_id=? AND user_id=?",
        (id, uid),
    ).rowcount:
        raise HTTPException(404, "Listing unavailable")
    s.commit()
