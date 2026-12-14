import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends, Request, Response, HTTPException

from ..database import db, first
from ..models import user_model as fields

hasher = PasswordHasher()


def get_user(s, email):
    return first(s.table("users").select(fields.USER_FIELDS).eq("email", email.lower()))


def create_user(s, data):
    if get_user(s, data.email):
        raise HTTPException(409, "Email already registered")
    return (
        s.table("users")
        .insert(
            dict(
                name=data.name.strip(),
                email=data.email.lower(),
                password_hash=hasher.hash(data.password),
            )
        )
        .execute()
        .data[0]
    )


def verify(s, data):
    u = get_user(s, data.email)
    if u and u["is_active"]:
        try:
            if hasher.verify(u["password_hash"], data.password):
                return u
        except (InvalidHashError, VerificationError):
            pass
    raise HTTPException(401, "Invalid email or password")


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def login(s, u, request: Request, response: Response):
    token = secrets.token_urlsafe(32)
    s.table("user_sessions").insert(
        dict(
            user_id=u["user_id"],
            token_hash=digest(token),
            expires_at=(datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        )
    ).execute()
    local_http = request.url.scheme == "http" and request.url.hostname in ("localhost", "127.0.0.1", "::1")
    response.set_cookie(
        "bin_session", token, max_age=7 * 86400, path="/api",
        secure=not local_http, httponly=True, samesite="strict",
    )
    return dict(name=u["name"], id=u["user_id"])


def current(request: Request, s=Depends(db)):
    token = request.cookies.get("bin_session")
    if token:
        row = first(
            s.table("user_sessions")
            .select(fields.SESSION_FIELDS)
            .eq("token_hash", digest(token))
            .is_("revoked_at", "null")
            .gt("expires_at", datetime.now(timezone.utc).isoformat())
        )
        if row and row["users"]["is_active"]:
            return {**row, **row["users"]}
    raise HTTPException(401, "Sign in to continue")
