"""Read-only check using the same credentials as FastAPI."""

import httpx
from fastapi import HTTPException
from postgrest.exceptions import APIError

from app.database import db
from app.models.listing_model import PUBLIC_FIELDS


def check():
    s = db()
    for table in ("cars", "listings"):
        print(
            table, s.table(table).select("*", count="exact", head=True).execute().count
        )
    active = (
        s.table("listings")
        .select(PUBLIC_FIELDS, count="exact")
        .eq("listing_status", "active")
        .limit(1)
        .execute()
    )
    print("Active catalog listings", active.count)


if __name__ == "__main__":
    try:
        check()
    except HTTPException as e:
        raise SystemExit(e.detail)
    except APIError as e:
        if e.code == "PGRST201":
            raise SystemExit(f"Ambiguous relationship (PGRST201): {e.message} {e.hint or ''}")
        raise SystemExit(
            f"Supabase Data API error ({e.code}). Check project, server key, permissions and schema."
        )
    except httpx.HTTPError:
        raise SystemExit("Cannot reach Supabase. Check URL and network.")
