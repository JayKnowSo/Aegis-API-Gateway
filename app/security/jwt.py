


from datetime import datetime, timedelta, timezone
import jwt  # PyJWT (replaces unmaintained python-jose)
import os

# No hardcoded fallback: a default secret would let anyone forge valid tokens.
# Fail fast at startup if the key is missing or too short for HS256 (RFC 7518 §3.2).
SECRET_KEY = os.getenv("SECRET_KEY", "")
MIN_SECRET_KEY_BYTES = 32
if len(SECRET_KEY.encode()) < MIN_SECRET_KEY_BYTES:
    raise RuntimeError(
        f"SECRET_KEY must be set and at least {MIN_SECRET_KEY_BYTES} bytes. "
        "Generate one with: python -c \"import secrets; print(secrets.token_urlsafe(48))\""
    )
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    # PyJWT 2.x returns str; cast kept as a defensive guarantee
    return str(token)
