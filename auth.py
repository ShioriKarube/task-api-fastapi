from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from sqlalchemy import select
from models import User
from schemas import UserRegister
from auth_utils import hash_pwd

router = APIRouter(prefix="/auth")

@router.post('/register', status_code=201)
async def register(data: UserRegister, db=Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=409, detail='Email exists')

    hashed_pwd = hash_pwd(data.password)

    user = User(email=data.email, hashed_password=hashed_pwd)
    db.add(user)
    await db.commit()

    return {'message': 'Register completed'}


@router.post('/login')
async def login():
    pass