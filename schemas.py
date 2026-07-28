from pydantic import BaseModel

class TaskCreate(BaseModel):
    title: str
    description: str| None
    done: bool

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str| None
    done: bool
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
