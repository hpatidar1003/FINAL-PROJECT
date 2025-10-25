from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Tuple

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.fernet import Fernet, InvalidToken


PBKDF2_ITERATIONS = 200_000
SALT_SIZE = 16


def _derive_key(password: str, salt: bytes) -> bytes:
    password_bytes = password.encode("utf-8")
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
        backend=default_backend(),
    )
    return kdf.derive(password_bytes)


def _to_fernet_key(raw_key: bytes) -> bytes:
    # Fernet expects urlsafe base64 key length 32 bytes. Use its API to convert.
    import base64

    return base64.urlsafe_b64encode(raw_key)


def encrypt_with_password(data: bytes, password: str) -> bytes:
    """Encrypt data with password; returns bytes: b"STEGAENC" + salt(16) + fernet_token.

    The magic header allows the decoder to auto-detect encryption.
    """
    salt = os.urandom(SALT_SIZE)
    raw_key = _derive_key(password, salt)
    f_key = _to_fernet_key(raw_key)
    token = Fernet(f_key).encrypt(data)
    return b"STEGAENC" + salt + token


def is_encrypted(blob: bytes) -> bool:
    return blob.startswith(b"STEGAENC") and len(blob) > len(b"STEGAENC") + SALT_SIZE


def decrypt_with_password(blob: bytes, password: str) -> bytes:
    if not is_encrypted(blob):
        return blob
    salt = blob[8:8 + SALT_SIZE]
    token = blob[8 + SALT_SIZE :]
    raw_key = _derive_key(password, salt)
    f_key = _to_fernet_key(raw_key)
    try:
        return Fernet(f_key).decrypt(token)
    except InvalidToken as exc:
        raise ValueError("Invalid password or corrupted data") from exc


