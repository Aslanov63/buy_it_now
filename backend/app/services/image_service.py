import io
import logging
import uuid

from fastapi import HTTPException
from PIL import Image, ImageOps


def link(s, path):
    return s.storage.from_("car-images").get_public_url(path)


def remove(s, paths):
    paths = [
        path for path in paths if path and ".." not in path and not path.startswith("/")
    ]
    if paths:
        try:
            s.storage.from_("car-images").remove(paths)
        except Exception:
            logging.warning("Storage cleanup failed for %s", paths)


def store(s, file, id, created):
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
        s.storage.from_("car-images").upload(
            path, buffer.getvalue(), {"content-type": "image/webp"}
        )
        created.append(path)
        paths.append(path)
    return paths
