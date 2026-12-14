from datetime import datetime, timezone

from fastapi import HTTPException

from ..database import first, pages
from ..models.car_model import vehicles
from ..models.listing_model import OWNER_FIELDS, PUBLIC_FIELDS
from .car_service import create_car, discard_car, serialize_car
from .image_service import link, remove, store
from .prediction_service import predict


def required(row):
    if not row:
        raise HTTPException(404, "Listing unavailable")
    return row


def get_listing(s, id, owner=None):
    query = (
        s.table("listings")
        .select(OWNER_FIELDS if owner is not None else "listing_id,phone")
        .eq("listing_id", id)
    )
    if owner is not None:
        query = query.eq("user_id", owner)
    else:
        query = query.in_("listing_status", ["active", "sold"])
    return required(first(query))


def serialize(s, row):
    car = serialize_car(row.pop("cars"))
    seller = row.pop("users")["name"]
    photos = sorted(
        row.pop("listing_images"), key=lambda x: (not x["is_main"], x["position"])
    )
    images = [link(s, x["storage_path"]) for x in photos]
    thumb = (
        link(s, photos[0]["thumbnail_path"] or photos[0]["storage_path"])
        if photos
        else None
    )
    return dict(**row, **car, seller=seller, images=images, thumbnail=thumb)


def get_all(s, owner=None):
    def query(last):
        q = s.table("listings").select(
            PUBLIC_FIELDS + (",phone" if owner is not None else "")
        )
        q = (
            q.eq("user_id", owner)
            if owner is not None
            else q.eq("listing_status", "active")
        )
        return q.lt("listing_id", last) if last is not None else q

    return [serialize(s, row) for row in pages(query, "listing_id")]


def view(s, id):
    row = required(
        first(
            s.table("listings")
            .select(PUBLIC_FIELDS)
            .eq("listing_id", id)
            .in_("listing_status", ["active", "sold"])
        )
    )
    # Compare-and-set prevents concurrent reads from overwriting a newer count.
    for _ in range(3):
        count = row["views_count"]
        if (
            s.table("listings")
            .update({"views_count": count + 1})
            .eq("listing_id", id)
            .eq("views_count", count)
            .execute()
            .data
        ):
            row["views_count"] = count + 1
            break
        row["views_count"] = required(
            first(s.table("listings").select("views_count").eq("listing_id", id))
        )["views_count"]
    return serialize(s, row)


def paths(images):
    return [img[k] for img in images for k in ("storage_path", "thumbnail_path")]


def create_listing(s, uid, data, files, id=None):
    old = get_listing(s, id, uid) if id is not None else None
    if data.model_name not in vehicles.get(data.brand_name, ()):
        # Allow an unchanged legacy pair only on its own listing.
        previous_car = old and first(
            s.table("cars").select("brand_name,model_name").eq("car_id", old["car_id"])
        )
        if previous_car != {"brand_name": data.brand_name, "model_name": data.model_name}:
            raise HTTPException(422, "Choose a model from the selected brand.")
    if len(files) > 15 or (not old and not files):
        raise HTTPException(422, "Choose 1–15 photos")
    price = predict(data)
    values = data.model_dump(
        include={"city", "listing_price_eur", "phone", "description"}
    )
    values.update(
        predicted_price_eur=price,
        predicted_at=datetime.now(timezone.utc).isoformat() if price else None,
    )
    car = create_car(s, data)
    values["car_id"] = car
    uploaded = []
    replaced = False
    previous = old["listing_images"] if old else []
    try:
        # Keep new listings private until all photo uploads have completed.
        if not old:
            id = (
                s.table("listings")
                .insert(dict(**values, user_id=uid, listing_status="draft"))
                .execute()
                .data[0]["listing_id"]
            )
        images = []
        for i, file in enumerate(files):
            full, thumb = store(s, file, id, uploaded)
            images.append(
                dict(
                    listing_id=id,
                    storage_path=full,
                    thumbnail_path=thumb,
                    position=i,
                    is_main=i == 0,
                )
            )
        if images:
            if previous:
                s.table("listing_images").delete().eq("listing_id", id).execute()
            replaced = True
            s.table("listing_images").insert(images).execute()
        update = values if old else {"listing_status": "active"}
        result = (
            s.table("listings")
            .update(update)
            .eq("listing_id", id)
            .eq("user_id", uid)
            .execute()
        )
        required(result.data)
    except Exception:
        if replaced:
            s.table("listing_images").delete().eq("listing_id", id).execute()
            if previous:
                s.table("listing_images").insert(
                    [dict(**img, listing_id=id) for img in previous]
                ).execute()
        if not old and id is not None:
            s.table("listings").delete().eq("listing_id", id).eq("user_id", uid).eq(
                "listing_status", "draft"
            ).execute()
        remove(s, uploaded)
        discard_car(s, car)
        raise
    if old:
        if replaced:
            remove(s, paths(previous))
        discard_car(s, old["car_id"])
    return id


def delete_listing(s, row):
    key = row["listing_id"]
    # Both dependent tables have ON DELETE CASCADE in the marketplace schema.
    required(
        s.table("listings")
        .delete()
        .eq("listing_id", key)
        .eq("user_id", row["user_id"])
        .execute()
        .data
    )
    remove(s, paths(row["listing_images"]))
    discard_car(s, row["car_id"])


def favorites(s, uid):
    def query(last):
        q = s.table("favorites").select("listing_id").eq("user_id", uid)
        return q.lt("listing_id", last) if last is not None else q

    return [x["listing_id"] for x in pages(query, "listing_id")]


def toggle(s, uid, id):
    get_listing(s, id)
    if (
        not s.table("favorites")
        .delete()
        .eq("user_id", uid)
        .eq("listing_id", id)
        .execute()
        .data
    ):
        s.table("favorites").insert(dict(user_id=uid, listing_id=id)).execute()
    return favorites(s, uid)


def sold(s, uid, id):
    required(
        s.table("listings")
        .update({"listing_status": "sold"})
        .eq("user_id", uid)
        .eq("listing_id", id)
        .execute()
        .data
    )


def valuation(s, id):
    from ..schemas.car_schema import CarInput
    from pydantic import ValidationError

    row = required(first(
        s.table("listings")
        .select("predicted_price_eur,cars!listings_car_id_fkey!inner(*,car_specs!car_specs_car_id_fkey(*))")
        .eq("listing_id", id)
        .in_("listing_status", ["active", "sold"])
    ))
    if row["predicted_price_eur"]:
        return row["predicted_price_eur"]
    try:
        car = CarInput.model_validate(serialize_car(row["cars"]))
    except ValidationError:
        return None
    return predict(car)
