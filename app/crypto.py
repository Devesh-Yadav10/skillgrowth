"""Encryption at rest for secrets stored in the database (the LLM API key).

The key comes from SKILLGROWTH_SECRET_KEY when set, otherwise from
data/secret.key, generated on first use. Keeping the key out of the SQLite
file means a copy of the database alone (shared for a bug report, left in a
sync folder) doesn't expose the API key. With the default key file, someone
who has the whole data/ directory still has both — set the env var to keep
the key somewhere else.
"""

import base64
import hashlib
import logging
import os

from cryptography.fernet import Fernet, InvalidToken

from app.db import DATA_DIR

ENV_KEY = "SKILLGROWTH_SECRET_KEY"
KEY_FILE = DATA_DIR / "secret.key"
PREFIX = "enc:v1:"

logger = logging.getLogger(__name__)


def _key_from_env(value: str) -> bytes:
    try:
        if len(base64.urlsafe_b64decode(value.encode())) == 32:
            return value.encode()
    except ValueError:
        pass
    # Any other string (a passphrase) is stretched into a valid Fernet key.
    return base64.urlsafe_b64encode(hashlib.sha256(value.encode()).digest())


def _key_from_file() -> bytes:
    if KEY_FILE.exists():
        return KEY_FILE.read_bytes().strip()
    key = Fernet.generate_key()
    try:
        fd = os.open(KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return KEY_FILE.read_bytes().strip()
    with os.fdopen(fd, "wb") as f:
        f.write(key)
    return key


def _fernet() -> Fernet:
    env = os.environ.get(ENV_KEY)
    return Fernet(_key_from_env(env) if env else _key_from_file())


def is_sealed(value: str) -> bool:
    return value.startswith(PREFIX)


def seal(plain: str) -> str:
    if not plain or is_sealed(plain):
        return plain
    return PREFIX + _fernet().encrypt(plain.encode()).decode()


def reveal(value: str) -> str:
    """Plaintext for a sealed value. Anything unsealed (a value saved before
    encryption existed, or a key typed into Settings' Test connection) is
    returned as-is. A value sealed with a different key comes back empty,
    so the user is asked to re-enter it instead of the app crashing."""
    if not is_sealed(value):
        return value
    try:
        return _fernet().decrypt(value[len(PREFIX) :].encode()).decode()
    except InvalidToken:
        logger.warning("Stored API key can't be decrypted with the current secret key; re-enter it in Settings")
        return ""
