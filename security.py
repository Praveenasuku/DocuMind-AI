
import hashlib
import uuid

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from config import settings


# ----------------------------------
# 1. PASSWORD HASHING
# ----------------------------------

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:

    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    )


# ----------------------------------
# 2. GENERATE ACCESS TOKEN
# ----------------------------------

def create_access_token(user_id: int) -> str:

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "type": "access",
        "exp": expire
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return token


# ----------------------------------
# 3. GENERATE REFRESH TOKEN
# ----------------------------------

def create_refresh_token(user_id: int) -> str:

    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    payload = {
        "sub": str(user_id),
        "type": "refresh",
        "jti": str(uuid.uuid4()),
        "exp": expire
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return token


# ----------------------------------
# 4. HASH REFRESH TOKEN
# ----------------------------------

def hash_refresh_token(token: str) -> str:

    hashed_token = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    return hashed_token
