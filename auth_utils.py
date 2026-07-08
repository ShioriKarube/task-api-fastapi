from passlib.context import CryptContext
from datetime import datetime, timezone, timedelta
from config import settings
from jose import jwt, JWTError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_pwd(plain_pwd: str) -> str:
    return pwd_context.hash(plain_pwd)

def verify_pwd(plain_pwd: str, hashed: str) -> bool:
    return pwd_context.verify(plain_pwd, hashed)

def create_access_token(user_id: int):
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=30)

    payload = {
        "sub": str(user_id),
        "exp": expires
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("sub")
        return user_id
    except JWTError:
        return None
