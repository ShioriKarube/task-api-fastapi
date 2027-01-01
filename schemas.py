from pydantic import BaseModel, Field, field_validator
from pydantic_core import PydanticCustomError
from datetime import date

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str| None = Field(max_length=1000)
    done: bool
    due_date: date | None = None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str| None
    done: bool
    due_date: date | None = None
    user_id: int

class UserRegister(BaseModel):
    email: str = Field(max_length=254)
    password: str

    @field_validator('password')
    @classmethod
    def check_password_length(cls, value: str) -> str:
        if len(value) < 16:
            raise PydanticCustomError(
                'password_too_short',
                'Password is too short. Please use at least 16 characters.'
            )
        # bcrypt only uses the first 72 bytes and silently ignores the rest
        if len(value.encode()) > 72:
            raise PydanticCustomError(
                'password_too_long',
                'Password is too long. Please use a shorter one.'
            )
        return value

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
