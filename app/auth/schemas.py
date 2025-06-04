from pydantic import BaseModel, EmailStr, Field


class RegisterWithEmailReq(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=100)


class LoginWithEmailReq(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=100)


class TokenPairSchema(BaseModel):
    access_token: str
    refresh_token: str


class UserSchema(BaseModel):
    id: int
    email: str


class CreateUserParams(BaseModel):
    email: EmailStr
    hashed_password: str | None
    google_user_id: str | None
    apple_user_id: str | None
    facebook_user_id: str | None


class UserRes(BaseModel):
    id: int
    email: str


class UserCredsRes(BaseModel):
    id: int
    email: str
    hashed_password: str
