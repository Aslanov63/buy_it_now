"""One server-side client, without a shared end-user auth session."""

import os
import re
from functools import lru_cache
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import HTTPException
from supabase import ClientOptions, create_client

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def api_key_only(request):
    # Modern sb_secret keys go in apikey, not a user JWT.
    request.headers.pop("authorization", None)


@lru_cache(maxsize=1)
def db():
    url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    key = os.getenv("SUPABASE_SECRET_KEY", "").strip()
    if not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co", url) or not key.startswith(
        "sb_secret_"
    ):
        raise HTTPException(
            503,
            "Set SUPABASE_URL and SUPABASE_SECRET_KEY in backend/.env and restart FastAPI.",
        )
    return create_client(
        url,
        key,
        options=ClientOptions(
            httpx_client=httpx.Client(
                timeout=20, event_hooks={"request": [api_key_only]}
            ),
            persist_session=False,
            auto_refresh_token=False,
            postgrest_client_timeout=20,
            postgrest_client_retry=False,
        ),
    )


def first(query):
    rows = query.limit(1).execute().data
    return rows[0] if rows else None


def pages(query, key):
    # Keyset pagination also handles projects with a reduced Max Rows setting.
    last = None
    while True:
        page = query(last).order(key, desc=True).limit(1000).execute().data
        if not page:
            return
        yield from page
        last = page[-1][key]
