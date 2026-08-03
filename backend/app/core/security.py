import secrets
import string
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.core.config import get_settings

_password_hasher = PasswordHasher()

_INVITE_CODE_ALPHABET = string.ascii_uppercase + string.digits
_INVITE_CODE_LENGTH = 6


class TokenScope(StrEnum):
    PLAYER = "player"
    ADMIN = "admin"


def hash_pin(raw_pin: str) -> str:
    return _password_hasher.hash(raw_pin)


def verify_pin(raw_pin: str, hashed_pin: str) -> bool:
    try:
        return _password_hasher.verify(hashed_pin, raw_pin)
    except VerifyMismatchError:
        return False


def generate_invite_code() -> str:
    return "".join(secrets.choice(_INVITE_CODE_ALPHABET) for _ in range(_INVITE_CODE_LENGTH))


def create_player_token(membership_id: str, room_id: str) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.player_token_expire_days)
    return _encode_token(
        {
            "scope": TokenScope.PLAYER,
            "membership_id": membership_id,
            "room_id": room_id,
            "exp": expire,
        }
    )


def create_admin_token(room_id: str) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(hours=settings.admin_token_expire_hours)
    return _encode_token(
        {
            "scope": TokenScope.ADMIN,
            "room_id": room_id,
            "exp": expire,
        }
    )


def decode_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])


def _encode_token(payload: dict[str, Any]) -> str:
    settings = get_settings()
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
