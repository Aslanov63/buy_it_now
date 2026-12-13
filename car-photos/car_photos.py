"""Standalone photo importer for BuyItNow. Run --help for options."""

import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import sqlite3
import time
import unicodedata
import uuid
from getpass import getpass
from pathlib import Path

import httpx
from dotenv import dotenv_values
from PIL import Image, ImageDraw, ImageFont, ImageOps

HOME = Path(__file__).resolve().parent
API = "https://commons.wikimedia.org/w/api.php"
UA = "BuyItNowUniversityDemo/1.1 (https://github.com/Aslanov63/buy_it_now)"
FIELDS = "brand_name,model_name,production_year,base_type"
LIMIT = 10 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 25000000


def norm(text):
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", text.lower()))


def label(row):
    return " ".join(str(row[k]) for k in FIELDS.split(","))


def metadata(info, key):
    val = info.get("extmetadata", {}).get(key, {}).get("value", "")
    return " ".join(html.unescape(re.sub("<[^>]+>", "", val)).split())


def candidates(client, row):
    brand, model = row["brand_name"], row["model_name"]
    if norm(model) in ("", "other", "another", "unknown"):
        return []
    params = dict(
        action="query",
        format="json",
        generator="search",
        gsrnamespace=6,
        gsrsearch=f"{brand} {model} filetype:bitmap",
        gsrlimit=25,
        prop="imageinfo",
        iiprop="url|extmetadata|mime|size",
        iiurlwidth=1280,
    )
    response = client.get(API, params=params)
    response.raise_for_status()
    payload = response.json()
    if "error" in payload:
        raise ValueError(payload["error"]["code"])
    result = []
    for page in payload.get("query", {}).get("pages", {}).values():
        title = page["title"]
        info = page.get("imageinfo", [{}])[0]
        if info.get("mime") != "image/jpeg" or info["width"] < max(480, info["height"]):
            continue
        if not all(norm(x) in norm(title) for x in (brand, model)):
            continue
        if re.search(
            r"interior|engine|dashboard|wheel|badge|brochure|logo|cockpit|detail|crash|tail.?light|scale model|rally",
            title,
            re.I,
        ):
            continue
        lic = metadata(info, "LicenseShortName")
        if not re.fullmatch(r"CC BY(-SA)? [1-4]\.0|Public domain|CC0", lic):
            continue
        artist = metadata(info, "Artist")
        source = info["descriptionurl"]
        if (
            not artist
            or len(artist) > 150
            or not source.startswith("https://commons.wikimedia.org/")
        ):
            continue
        license_url = metadata(info, "LicenseUrl")
        if lic.startswith("CC BY") and not license_url:
            continue
        years = [int(y) for y in re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", title)]
        delta = min((abs(y - row["production_year"]) for y in years), default=6)
        body = row["base_type"]
        score = min(delta, 10) - (4 if body in title.lower() else 0)
        url = info.get("thumburl") or info["url"]
        if not url.startswith("https://upload.wikimedia.org/"):
            continue
        credit = f"{title} | {artist} | {lic} {license_url} | {source}"
        if len(credit) > 550:
            continue
        result.append(dict(score=score, url=url, credit=credit, source=source))
    return sorted(result, key=lambda x: x["score"])


def download(client, url):
    with client.stream("GET", url) as r:
        r.raise_for_status()
        buf = bytearray()
        for block in r.iter_bytes():
            buf.extend(block)
            if len(buf) > LIMIT:
                raise ValueError("Too large")
    with Image.open(io.BytesIO(buf), formats=["JPEG"]) as pic:
        if pic.width * pic.height > 25000000:
            raise ValueError("Too many pixels")
        pic.verify()
    return bytes(buf)


def render(raw, credit, size):
    with Image.open(io.BytesIO(raw), formats=["JPEG"]) as pic:
        im = ImageOps.exif_transpose(pic).convert("RGB")
    im.thumbnail((size, size))
    for font in [
        "arial.ttf",
        "DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]:
        try:
            face = ImageFont.truetype(font, 14 if size > 500 else 10)
            break
        except OSError:
            face = ImageFont.load_default(size=11)
    lines = []
    for word in ("Illustration only | Resized & labelled | " + credit).split():
        if not lines or face.getlength(lines[-1] + " " + word) > im.width - 18:
            lines.append("")
        for ch in word:
            if face.getlength(lines[-1] + ch) > im.width - 18:
                lines.append("")
            lines[-1] += ch
        lines[-1] += " "
    step = 19 if size > 500 else 14
    canvas = Image.new("RGB", (im.width, im.height + step * len(lines) + 12), "#191919")
    canvas.paste(im)
    draw = ImageDraw.Draw(canvas)
    for i, line in enumerate(lines):
        draw.text((7, im.height + 4 + i * step), line, font=face, fill="white")
    out = io.BytesIO()
    canvas.save(out, "WEBP", quality=80)
    return out.getvalue()


def files(row, raw, credit):
    name = uuid.uuid4().hex + ".webp"
    return {
        f"{row['listing_id']}/{folder}/{name}": render(raw, credit, size)
        for folder, size in [("full", 1280), ("thumbnails", 480)]
    }


class Local:
    def __init__(self, path, uploads):
        path = path.resolve(strict=True)
        self.root = uploads or path.parent / "uploads"
        self.conn = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=10)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")

    def rows(self):
        return [
            dict(row)
            for row in self.conn.execute("""
        SELECT l.listing_id,l.car_id,c.brand_name,c.model_name,c.production_year,c.base_type
        FROM listings l JOIN cars c ON l.car_id=c.car_id
        WHERE l.listing_status='active'
        AND NOT EXISTS (SELECT 1 FROM listing_images i WHERE i.listing_id=l.listing_id)
        ORDER BY l.listing_id""")
        ]

    def save(self, row, pics):
        done = []
        try:
            with self.conn as db:
                db.execute("BEGIN IMMEDIATE")
                key = row["listing_id"]
                valid = db.execute(
                    """SELECT 1 FROM listings WHERE listing_id=? AND car_id=?
                AND listing_status='active' AND NOT EXISTS (
                SELECT 1 FROM listing_images WHERE listing_id=?)""",
                    (key, row["car_id"], key),
                ).fetchone()
                if not valid:
                    return False
                for path, data in pics.items():
                    dest = self.root / path
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with dest.open("xb") as file:
                        done.append(dest)
                        file.write(data)
                db.execute(
                    """INSERT INTO listing_images
                  (listing_id,storage_path,thumbnail_path,position,is_main) VALUES (?,?,?,0,1)""",
                    (key, *pics),
                )
            return True
        except BaseException:
            for dest in done:
                dest.unlink(missing_ok=True)
            raise


class Cloud:
    def __init__(self):
        cfg = {**dotenv_values(HOME / ".env"), **os.environ}
        url = cfg.get(
            "SUPABASE_URL", "https://nwdwrwhzorsajmpfsnph.supabase.co"
        ).rstrip("/")
        if not re.fullmatch(r"https://[a-z0-9]+\.supabase\.co", url):
            raise ValueError("Invalid Supabase URL")
        print("Supabase:", url)
        key = cfg.get("SUPABASE_SECRET_KEY") or getpass(
            "Supabase secret key (hidden): "
        )
        if not key.startswith("sb_secret_"):
            raise ValueError("Expected sb_secret_ key")
        self.client = httpx.Client(base_url=url, headers={"apikey": key}, timeout=40)

    def query(self, table, **params):
        return (
            self.client.get("/rest/v1/" + table, params=params)
            .raise_for_status()
            .json()
        )

    def rows(self):
        items = []
        last = 0
        while True:
            batch = self.query(
                "listings",
                select="listing_id,car_id,cars!inner("
                + FIELDS
                + "),listing_images(image_id)",
                listing_status="eq.active",
                listing_id=f"gt.{last}",
                order="listing_id.asc",
                limit=200,
            )
            if not batch:
                break
            last = batch[-1]["listing_id"]
            for r in batch:
                if not r.pop("listing_images"):
                    r.update(r.pop("cars"))
                    items.append(r)
        return items

    def save(self, row, pics):
        key = row["listing_id"]
        valid = self.query(
            "listings",
            select="listing_images(image_id)",
            listing_id=f"eq.{key}",
            car_id="eq." + str(row["car_id"]),
            listing_status="eq.active",
        )
        if not valid or valid[0]["listing_images"]:
            return False
        done = []
        bucket = "/storage/v1/object/car-images"
        full, thumb = pics
        inserting = False
        try:
            for path, data in pics.items():
                self.client.post(
                    bucket + "/" + path,
                    content=data,
                    headers={"Content-Type": "image/webp"},
                ).raise_for_status()
                done.append(path)
            inserting = True
            res = self.client.post(
                "/rest/v1/listing_images",
                json=dict(
                    listing_id=key,
                    position=0,
                    is_main=True,
                    storage_path=full,
                    thumbnail_path=thumb,
                ),
            )
            if 400 <= res.status_code < 500:
                inserting = False
            res.raise_for_status()
            return True
        except BaseException:
            if done and not inserting:
                self.client.request(
                    "DELETE", bucket, json={"prefixes": done}
                ).raise_for_status()
            elif done:
                print("Check Storage after uncertain result:", done)
            raise


def process(db, args):
    rows = db.rows()
    print("Active listings without photos:", len(rows))
    if args.limit:
        rows = rows[: args.limit]
    if args.count:
        return
    cache = HOME / "cache"
    cache.mkdir(exist_ok=True)
    stats = {}
    searches = {}
    cards = []
    with (
        httpx.Client(timeout=25, headers={"User-Agent": UA}) as web,
        (HOME / "report.csv").open("w", encoding="utf-8-sig", newline="") as log,
    ):
        writer = csv.writer(log)
        writer.writerow(["listing_id", "vehicle", "status", "source"])
        for row in rows:
            key = row["listing_id"]
            title = label(row)
            status = "missing"
            source = ""
            stop = False
            try:
                pair = (
                    row["brand_name"],
                    row["model_name"],
                    row["production_year"],
                    row["base_type"],
                )
                token = hashlib.sha256(json.dumps(pair).encode()).hexdigest()[:20]
                path = cache / (token + ".jpg")
                meta = cache / (token + ".json")
                if not (path.exists() and meta.exists()) and not args.reviewed:
                    if pair not in searches:
                        time.sleep(1.2)
                        searches[pair] = candidates(web, row)
                        for option in searches[pair][:3]:
                            try:
                                time.sleep(1)
                                raw = download(web, option["url"])
                            except httpx.HTTPStatusError as err:
                                if err.response.status_code in (400, 404):
                                    continue
                                raise
                            except (OSError, ValueError, Image.DecompressionBombError):
                                continue
                            option["digest"] = hashlib.sha256(raw).hexdigest()
                            meta.write_text(json.dumps(option), encoding="utf8")
                            path.write_bytes(raw)
                            break
                if path.exists() and meta.exists():
                    option = json.loads(meta.read_text(encoding="utf8"))
                    source = option["source"]
                    raw = path.read_bytes()
                    if hashlib.sha256(raw).hexdigest() != option["digest"]:
                        raise ValueError("Cache mismatch")
                    cards.append(
                        f'<article><img loading="lazy" src="cache/{path.name}"><b>#{key} {html.escape(title)}</b><p>{path.name}</p><small>{html.escape(option["credit"])}</small></article>'
                    )
                    status = "preview"
                    if args.apply:
                        status = (
                            "saved"
                            if db.save(row, files(row, raw, option["credit"]))
                            else "skipped"
                        )
            except httpx.HTTPStatusError as exc:
                code = exc.response.status_code
                host = exc.request.url.host
                status = f"{host} HTTP {code}"
                stop = code in (401, 403, 429) or host.endswith(".supabase.co")
            except httpx.RequestError as exc:
                status = type(exc).__name__
                stop = True
            except (OSError, ValueError, Image.DecompressionBombError) as exc:
                status = type(exc).__name__
            stats[status] = stats.get(status, 0) + 1
            print(key, title, status, flush=True)
            writer.writerow([key, "Vehicle: " + title, status, source])
            log.flush()
            if stop:
                break
    (HOME / "review.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Vehicle photos</title><style>body{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px;font:16px Arial}article{overflow-wrap:anywhere}img{width:100%;height:220px;object-fit:contain;display:block}</style>'
        + "".join(cards),
        encoding="utf8",
    )
    print(stats)
    if rows and stop:
        raise SystemExit("Stopped. Check access or rate limits before retrying.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--sqlite", type=Path, help="Existing SQLite file")
    target.add_argument(
        "--supabase", action="store_true", help="Use Supabase REST and car-images"
    )
    parser.add_argument(
        "--uploads", type=Path, help="Override local backend/uploads directory"
    )
    parser.add_argument("--limit", type=int)
    parser.add_argument(
        "--count", action="store_true", help="Only count eligible listings"
    )
    parser.add_argument(
        "--apply", action="store_true", help="Attach photos automatically"
    )
    parser.add_argument("--reviewed", action="store_true", help="Use cached files only")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if args.reviewed and not args.apply:
        parser.error("--reviewed requires --apply")
    if args.supabase and args.uploads:
        parser.error("--uploads is local only")
    db = Cloud() if args.supabase else Local(args.sqlite, args.uploads)
    try:
        process(db, args)
    finally:
        if args.supabase:
            db.client.close()
        else:
            db.conn.close()


if __name__ == "__main__":
    main()
