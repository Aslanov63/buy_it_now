from pydantic import BaseModel, EmailStr, Field


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class Signup(Credentials):
    password: str = Field(min_length=8, max_length=128, pattern=r"[0-9]")
    name: str = Field(min_length=1, max_length=60, pattern=r"\S")
