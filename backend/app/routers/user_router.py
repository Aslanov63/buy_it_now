from fastapi import APIRouter, Depends

from ..database import db
from ..schemas.user_schema import Credentials, Signup
from ..services.user_service import create_user, current, login, verify

router = APIRouter()


@router.get("/me")
def profile(session=Depends(current), s=Depends(db)):
    return dict(name=session["name"], email=session["email"], id=session["user_id"])


@router.post("/signup")
def register(data: Signup, s=Depends(db)):
    return login(s, create_user(s, data))


@router.post("/signin")
def signin(data: Credentials, s=Depends(db)):
    return login(s, verify(s, data))


@router.post("/signout")
def logout(session=Depends(current), s=Depends(db)):
    s.execute("DELETE FROM user_sessions WHERE session_id=?", (session["session_id"],))
    s.commit()
