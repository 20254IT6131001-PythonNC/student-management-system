# -*- coding: utf-8 -*-
"""Định nghĩa dữ liệu tài khoản người dùng và hàm băm/kiểm tra mật khẩu (PBKDF2)."""

import hashlib
import hmac
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone

PBKDF2_ITERATIONS = 200_000
SALT_BYTES = 16


@dataclass
class User:
    """Đại diện một tài khoản người dùng."""

    username: str
    password_hash: str
    role: str = "user"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


def hash_password(password: str) -> str:
    """Băm mật khẩu bằng PBKDF2-HMAC-SHA256, trả về chuỗi "salt$hash" (hex)."""
    salt = os.urandom(SALT_BYTES)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"{salt.hex()}${hash_bytes.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    """Kiểm tra mật khẩu nhập vào có khớp với password_hash đã lưu hay không."""
    try:
        salt_hex, hash_hex = password_hash.split("$", 1)
    except ValueError:
        return False
    salt = bytes.fromhex(salt_hex)
    hash_thu = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return hmac.compare_digest(hash_thu.hex(), hash_hex)
