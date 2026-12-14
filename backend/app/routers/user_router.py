from fastapi import APIRouter, Depends, Request, Response

from ..security import limit_auth

from ..database import db
from ..schemas.user_schema import Credentials, Signup
from ..services.user_service import create_user, current, login, verify

router = APIRouter()


@router.get("/me")
def profile(session=Depends(current), s=Depends(db)):
    return dict(name=session["name"], email=session["email"], id=session["user_id"])


@router.post("/signup", dependencies=[Depends(limit_auth)])
def register(data: Signup, request: Request, response: Response, s=Depends(db)):
    return login(s, create_user(s, data), request, response)


@router.post("/signin", dependencies=[Depends(limit_auth)])
def signin(data: Credentials, request: Request, response: Response, s=Depends(db)):
    return login(s, verify(s, data), request, response)


@router.post("/signout")
def logout(response: Response, session=Depends(current), s=Depends(db)):
    response.delete_cookie("bin_session", path="/api")
    s.table("user_sessions").delete().eq("session_id", session["session_id"]).execute()
