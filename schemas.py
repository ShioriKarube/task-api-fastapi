from pydantic import BaseModel, Field
from datetime import date

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str| None = Field(max_length=100)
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
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
