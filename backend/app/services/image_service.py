import io
import logging
import os
import uuid
from pathlib import Path

import httpx
from fastapi import HTTPException
from PIL import Image, ImageOps

from ..database import local, storage_key

root = Path(os.getenv("UPLOAD_DIR", "uploads"))
root.mkdir(exist_ok=True)
base = os.getenv("SUPABASE_URL", "").rstrip("/") + "/storage/v1/object"


def storage_headers(key):
    headers = {"apikey": key}
    if key and not key.startswith("sb_secret_"):
        headers["Authorization"] = "Bearer " + key
    return headers


headers = storage_headers(storage_key)


def link(path):
    if path.startswith("demo/"):
        return "/" + path
    return "/uploads/" + path if local else base + "/public/car-images/" + path


def remove(paths):
    for path in paths:
        if not path or path.startswith("demo/") or ".." in path or path.startswith("/"):
            continue
        try:
            if local:
                (root / path).unlink(missing_ok=True)
            else:
                httpx.request(
                    "DELETE",
                    base + "/car-images",
                    headers=headers,
                    json={"prefixes": [path]},
                ).raise_for_status()
        except (OSError, httpx.HTTPError):
            logging.warning("Storage cleanup failed for %s", path)


def store(file, id, created):
    raw = file.file.read(10485761)
    if len(raw) > 10485760:
        raise HTTPException(413, "Photo exceeds 10 MB")
    try:
        pic = Image.open(io.BytesIO(raw), formats=["JPEG", "PNG", "WEBP"])
        if pic.width * pic.height > 25000000:
            raise ValueError()
        pic = ImageOps.exif_transpose(pic).convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(422, "Use valid JPEG, PNG or WebP up to 25 MP")
    paths = []
    name = uuid.uuid4().hex + ".webp"
    for folder, size in [("full", 1600), ("thumbnails", 480)]:
        path = f"{id}/{folder}/{name}"
        pic.thumbnail((size, size))
        buffer = io.BytesIO()
        pic.save(buffer, "WEBP", quality=82)
        created.append(path)
        if local:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes(buffer.getvalue())
        else:
            httpx.post(
                base + "/car-images/" + path,
                headers={**headers, "Content-Type": "image/webp"},
                content=buffer.getvalue(),
                timeout=20,
            ).raise_for_status()
        paths.append(path)
    return paths
