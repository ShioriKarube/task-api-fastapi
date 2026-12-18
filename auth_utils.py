from passlib.context import CryptContext
from datetime import datetime, timezone, timedelta
from config import settings
from jose import jwt, JWTError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_pwd(plain_pwd: str) -> str:
    """
    Hash a plaintext password using bcrypt.

    Each call returns a different hash for the same input, since bcrypt
    generates a new random salt internally. Use verify_pwd() to check a
    plaintext password against a stored hash.
    """
    return pwd_context.hash(plain_pwd)

def verify_pwd(plain_pwd: str, hashed: str) -> bool:
    """
    Verify a plaintext password against a stored bcrypt hash.

    Extracts the salt embedded in the stored hash, re-hashes the provided
    plaintext with it, and checks for a match.
    """
    return pwd_context.verify(plain_pwd, hashed)

# Dummy hash is used when the email is not registered
DUMMY_HASH = hash_pwd("dummy-password-for-timing")

def create_access_token(user_id: int):
    """
    Issue a signed JWT access token for a given user.

    Encodes the user_id as the token subject and sets a 30 minute expiration.
    The token is signed with the app's SECRET_KEY using HS256.
    """
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=30)

    payload = {
        "sub": str(user_id),
        "exp": expires
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def decode_access_token(token: str):
    """
    Decode and validate a JWT access token.

    Returns the user_id if the token is valid and not expired. Returns None if
    the token is invalid, expired, or has an invalid signature.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("sub")
        return user_id
    except JWTError:
        return None
