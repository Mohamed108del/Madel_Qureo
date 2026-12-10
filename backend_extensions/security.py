"""Authentication, PBKDF2 password hashing, and JWT utilities."""

import hashlib
import hmac
import os
import secrets
import time
import jwt

JWT_ALG = "HS256"
JWT_TTL_SEC = 86400 * 7


def _jwt_secret() -> str:
    return os.environ.get("MADEL_JWT_SECRET", "dev-only-change-in-production-madel-secret-2026")


def hash_password(password: str, salt: str | None = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 200_000)
    return f"pbkdf2_sha256$200000${salt_hex}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        alg, iters, salt_hex, expected_hex = stored_hash.split("$", 3)
        if alg != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iters))
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


def create_token(subject: str, role: str, ttl: int = JWT_TTL_SEC) -> str:
    now = int(time.time())
    payload = {"sub": subject, "role": role, "iat": now, "exp": now + ttl}
    return jwt.encode(payload, _jwt_secret(), algorithm=JWT_ALG)


def decode_token(token: str) -> dict:
    return jwt.decode(token, _jwt_secret(), algorithms=[JWT_ALG])
