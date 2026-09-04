from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from sqlalchemy import select
from models import User
from schemas import UserRegister, UserLogin, TokenResponse
from auth_utils import hash_pwd, verify_pwd, create_access_token, decode_access_token
from fastapi.security import HTTPBearer

router = APIRouter(prefix="/auth")

@router.post('/register', status_code=201)
async def register(data: UserRegister, db=Depends(get_db)):
    """
    Register a new user account.

    Creates a user with the given email and bcrypt-hashed password.
    Raises 409 if the email is already registered.
    """
    result = await db.execute(select(User).where(User.email == data.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=409, detail='Email exists')

    hashed_pwd = hash_pwd(data.password)

    user = User(email=data.email, hashed_password=hashed_pwd)
    db.add(user)
    await db.commit()

    return {'message': 'Register completed'}


@router.post('/login', response_model=TokenResponse)
async def login(data: UserLogin, db=Depends(get_db)):
    """
    Authenticate a user and issue a JWT access token.

    Verifies the email and password against stored credentials.
    Raises 401 if the email doesn't exist or the password is incorrect.

    """
    result = await db.execute(select(User).where(User.email == data.email))
    existing_user = result.scalar_one_or_none()

    if existing_user is None:
        raise HTTPException(status_code=401, detail={'message': 'Invalid email or password'})

    verified_pwd = verify_pwd(data.password, existing_user.hashed_password)
    if not verified_pwd:
        raise HTTPException(status_code=401, detail={'message': 'Invalid email or password'})

    return {
        "access_token": create_access_token(user_id=existing_user.id),
        "token_type": "bearer"
    }

security = HTTPBearer()

async def get_current_user(credentials=Depends(security), db=Depends(get_db)):
    """
    Resolve the current authenticated user from a bearer token.

    Decodes the JWT from the Authorization header and looks up the corresponding user
    in the database. Both an invalid/expired token and a valid token for a since-deleted user
    raise the same 401 error, so callers can't distinguish the two cases.
    """
    token = credentials.credentials
    user_id = decode_access_token(token)

    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = await db.get(User, int(user_id))

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    return user
