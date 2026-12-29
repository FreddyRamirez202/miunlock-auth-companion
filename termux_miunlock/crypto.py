"""Cryptographic primitives for the Xiaomi Mi Unlock API protocol.

Uses the audited `cryptography` library (OpenSSL backend) for AES-128-CBC + PKCS7
and Python's standard `hmac`/`hashlib` for HMAC-SHA1 and SHA-1 signatures.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
from typing import Dict, Tuple

from cryptography.hazmat.primitives import padding as sym_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from .constants import DEFAULT_AES_IV, UNLOCK_HMAC_KEY


def aes128_cbc_encrypt(plaintext: bytes, key: bytes, iv: bytes = DEFAULT_AES_IV) -> bytes:
    """Encrypt bytes using AES-128-CBC with PKCS7 padding."""
    if len(key) != 16:
        raise ValueError(f"AES-128 key must be 16 bytes, got {len(key)}")
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(plaintext) + padder.finalize()
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    return encryptor.update(padded) + encryptor.finalize()


def aes128_cbc_decrypt(ciphertext: bytes, key: bytes, iv: bytes = DEFAULT_AES_IV) -> bytes:
    """Decrypt bytes using AES-128-CBC with PKCS7 padding."""
    if len(key) != 16:
        raise ValueError(f"AES-128 key must be 16 bytes, got {len(key)}")
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = sym_padding.PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()


def cloud_service_encrypt(data: str, ssecurity_b64: str) -> str:
    """Encrypt a UTF-8 parameter string with the base64-encoded ssecurity AES key."""
    key = base64.b64decode(ssecurity_b64)
    encrypted = aes128_cbc_encrypt(data.encode("utf-8"), key)
    return base64.b64encode(encrypted).decode("ascii")


def cloud_service_decrypt(data_b64: str, ssecurity_b64: str) -> str:
    """Decrypt a base64 response body using the base64-encoded ssecurity AES key."""
    key = base64.b64decode(ssecurity_b64)
    raw = base64.b64decode(data_b64)
    decrypted = aes128_cbc_decrypt(raw, key)
    return decrypted.decode("utf-8")


def canonical_query(params: Dict[str, str]) -> str:
    """Build sorted key=value&... query string for signing."""
    return "&".join(f"{k}={params[k]}" for k in sorted(params.keys()))


def sign_hmac_sha1(method: str, path: str, params: Dict[str, str], hmac_key: bytes = UNLOCK_HMAC_KEY) -> str:
    """Compute HMAC-SHA1 hex signature over `METHOD\\nPATH\\nSORTED_QUERY`."""
    message = f"{method.upper()}\n{path}\n{canonical_query(params)}".encode("utf-8")
    return hmac.new(hmac_key, message, hashlib.sha1).hexdigest()


def sign_sha1_params(method: str, path: str, encrypted_params: Dict[str, str], ssecurity_b64: str) -> str:
    """Compute SHA-1 base64 signature over `METHOD&PATH&SORTED_ENCRYPTED_QUERY&SSECURITY`."""
    payload = f"{method.upper()}&{path}&{canonical_query(encrypted_params)}&{ssecurity_b64}".encode("utf-8")
    return base64.b64encode(hashlib.sha1(payload).digest()).decode("ascii")


def compute_client_sign(nonce: str, ssecurity_b64: str) -> str:
    """Compute clientSign for Xiaomi STS serviceToken exchange."""
    raw = f"nonce={nonce}&{ssecurity_b64}".encode("utf-8")
    return base64.b64encode(hashlib.sha1(raw).digest()).decode("ascii")


def prepare_signed_request(
    method: str,
    path: str,
    params: Dict[str, str],
    ssecurity_b64: str,
    encrypt: bool = True,
) -> Tuple[Dict[str, str], str]:
    """Sign (and optionally AES-encrypt) request parameters according to Xiaomi Mi Unlock v2/v3 protocol."""
    working = dict(params)
    working["sign"] = sign_hmac_sha1(method, path, working)

    if encrypt:
        encrypted = {k: cloud_service_encrypt(v, ssecurity_b64) for k, v in working.items()}
    else:
        encrypted = working

    encrypted["signature"] = sign_sha1_params(method, path, encrypted, ssecurity_b64)
    return encrypted, canonical_query(encrypted)
