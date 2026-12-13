import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends, Header, HTTPException

from ..database import db
from ..models import user_model as sql

hasher = PasswordHasher()


def get_user(s, email):
    return s.one(sql.GET_USER, (email.lower(),))


def create_user(s, data):
    u = s.one(
        sql.CREATE_USER,
        (data.name.strip(), data.email.lower(), hasher.hash(data.password)),
    )
    if not u:
        raise HTTPException(409, "Email already registered")
    return u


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


def login(s, u):
    token = secrets.token_urlsafe(32)
    s.execute(
        sql.CREATE_SESSION,
        (u["user_id"], digest(token), datetime.now(timezone.utc) + timedelta(days=7)),
    )
    s.commit()
    return dict(token=token, name=u["name"], id=u["user_id"])


def current(s=Depends(db), authorization: str = Header("")):
    row = s.one(
        sql.GET_SESSION,
        (digest(authorization.removeprefix("Bearer ")), datetime.now(timezone.utc)),
    )
    if not row:
        raise HTTPException(401, "Sign in to continue")
    return row
