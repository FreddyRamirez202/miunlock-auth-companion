"""Tests for termux_miunlock.crypto (AES-128-CBC, HMAC-SHA1, SHA-1 signing)."""

from __future__ import annotations

import base64

import pytest

from termux_miunlock.crypto import (
    aes128_cbc_decrypt,
    aes128_cbc_encrypt,
    canonical_query,
    cloud_service_decrypt,
    cloud_service_encrypt,
    compute_client_sign,
    prepare_signed_request,
    sign_hmac_sha1,
    sign_sha1_params,
)


class TestAes128Cbc:
    @pytest.mark.parametrize(
        "plaintext",
        [
            b"",
            b"hello",
            b"0123456789abcdef",  # exact 16-byte block
            "hola mundo — Xiaomi Mi Unlock 🔐".encode("utf-8"),
        ],
    )
    def test_encrypt_decrypt_roundtrip(self, plaintext: bytes) -> None:
        key = b"0123456789abcdef"
        ct = aes128_cbc_encrypt(plaintext, key)
        assert ct != plaintext
        assert len(ct) % 16 == 0
        assert aes128_cbc_decrypt(ct, key) == plaintext

    @pytest.mark.parametrize("bad_key", [b"", b"short", b"x" * 15, b"x" * 24, b"x" * 32])
    def test_wrong_key_length_rejected(self, bad_key: bytes) -> None:
        with pytest.raises(ValueError, match="16 bytes"):
            aes128_cbc_encrypt(b"payload", bad_key)
        with pytest.raises(ValueError, match="16 bytes"):
            aes128_cbc_decrypt(b"0123456789abcdef", bad_key)


class TestCloudServiceCrypto:
    def test_cloud_service_encrypt_decrypt_roundtrip(self) -> None:
        ssecurity_b64 = base64.b64encode(b"abcdef0123456789").decode("ascii")
        original = '{"code":0,"nonce":"abc123","encryptData":"deadbeef"}'
        enc = cloud_service_encrypt(original, ssecurity_b64)
        assert enc != original
        assert cloud_service_decrypt(enc, ssecurity_b64) == original


class TestSigningAndRequestPrep:
    def test_sign_hmac_sha1_deterministic_and_order_independent(self) -> None:
        s1 = sign_hmac_sha1("POST", "/api/v2/nonce", {"sid": "miui_unlocktool_client", "r": "abc"})
        s2 = sign_hmac_sha1("post", "/api/v2/nonce", {"r": "abc", "sid": "miui_unlocktool_client"})
        assert s1 == s2
        assert len(s1) == 40  # SHA-1 hex digest

    def test_sign_sha1_params_deterministic_and_order_independent(self) -> None:
        ssec = base64.b64encode(b"0123456789abcdef").decode("ascii")
        sig1 = sign_sha1_params("POST", "/api/v2/nonce", {"b": "2", "a": "1"}, ssec)
        sig2 = sign_sha1_params("post", "/api/v2/nonce", {"a": "1", "b": "2"}, ssec)
        assert sig1 == sig2
        assert len(base64.b64decode(sig1)) == 20  # SHA-1 digest

    def test_compute_client_sign_deterministic(self) -> None:
        ssec = base64.b64encode(b"0123456789abcdef").decode("ascii")
        c1 = compute_client_sign("987654321", ssec)
        c2 = compute_client_sign("987654321", ssec)
        assert c1 == c2
        assert c1 != compute_client_sign("111111111", ssec)

    def test_prepare_signed_request_sorted_and_encrypted(self) -> None:
        ssec = base64.b64encode(b"0123456789abcdef").decode("ascii")
        params_a = {"z": "last", "a": "first"}
        params_b = {"a": "first", "z": "last"}

        enc_a, query_a = prepare_signed_request("POST", "/api/v2/nonce", params_a, ssec, encrypt=True)
        enc_b, query_b = prepare_signed_request("POST", "/api/v2/nonce", params_b, ssec, encrypt=True)

        assert enc_a == enc_b
        assert query_a == query_b
        assert query_a == canonical_query(enc_a)
        assert "sign" in enc_a
        assert "signature" in enc_a
        assert cloud_service_decrypt(enc_a["a"], ssec) == "first"
        assert cloud_service_decrypt(enc_a["z"], ssec) == "last"
        assert list(k.split("=", 1)[0] for k in query_a.split("&")) == sorted(enc_a.keys())
