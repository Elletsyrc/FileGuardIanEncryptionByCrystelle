"""AES-256-GCM file encryption with a password-derived (scrypt) key."""
import os
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"FGRD1"
LIMIT = 500 * 1024 * 1024


def _cipher(password, salt):
    kdf = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1)
    return AESGCM(kdf.derive(password.encode("utf-8")))


def _read(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError("Choose an existing file.")
    if path.stat().st_size > LIMIT:
        raise ValueError("File is over the 500 MB limit.")
    return path, path.read_bytes()


def _write_new(path, data):
    """Never overwrite: add a number if the name is taken."""
    target, n = path, 1
    while target.exists():
        target = path.with_name(f"{path.stem} ({n}){path.suffix}")
        n += 1
    f = open(target, "xb")
    try:
        with f:
            f.write(data)
    except OSError:
        target.unlink()
        raise
    return target


def encrypt_file(path, password):
    if len(password) < 10:
        raise ValueError("Use a password of at least 10 characters.")
    path, data = _read(path)
    salt, nonce = os.urandom(16), os.urandom(12)
    sealed = _cipher(password, salt).encrypt(nonce, data, MAGIC)
    return _write_new(path.with_name(path.name + ".enc"),
                      MAGIC + salt + nonce + sealed)


def decrypt_file(path, password):
    path, blob = _read(path)
    if len(blob) < 49 or not blob.startswith(MAGIC):
        raise ValueError("This file was not encrypted by File Guard.")
    salt, nonce, sealed = blob[5:21], blob[21:33], blob[33:]
    try:
        data = _cipher(password, salt).decrypt(nonce, sealed, MAGIC)
    except InvalidTag:
        raise ValueError("Wrong password, or the file was altered.")
    name = path.stem if path.suffix == ".enc" else path.name + ".dec"
    return _write_new(path.with_name(name), data)
