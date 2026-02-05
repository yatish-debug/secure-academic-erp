from __future__ import annotations

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings


class EncryptionError(Exception):
    pass


def _get_fernet() -> Fernet:
    if not settings.FERNET_KEY or settings.FERNET_KEY == "change-this":
        raise EncryptionError("FERNET_KEY is not set")
    key = settings.FERNET_KEY.encode("utf-8")
    return Fernet(key)


def encrypt_text(value: str | None) -> str | None:
    if value is None:
        return None
    fernet = _get_fernet()
    return fernet.encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_text(value: str | None) -> str | None:
    if value is None:
        return None
    fernet = _get_fernet()
    try:
        return fernet.decrypt(value.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise EncryptionError("Failed to decrypt value") from exc