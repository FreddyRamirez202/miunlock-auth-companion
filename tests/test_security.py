"""Tests for termux_miunlock.security and SafeRedirectHandler."""

from __future__ import annotations

import os
import stat
import urllib.request
from pathlib import Path

import pytest

from termux_miunlock.constants import ALLOWED_EXACT_HOSTS, REGION_HOSTS
from termux_miunlock.http_client import SafeRedirectHandler
from termux_miunlock.security import (
    SecureTempTokenFile,
    SecurityError,
    redact_sensitive,
    validate_device_token,
    validate_hex_token,
    validate_product,
    validate_url,
)


class TestValidateUrl:
    @pytest.mark.parametrize(
        "url",
        [
            *[f"https://{host}/api/v2/nonce" for host in sorted(ALLOWED_EXACT_HOSTS)],
            *[f"{base}/api/v3/ahaUnlock" for base in REGION_HOSTS.values()],
            "https://sub.account.xiaomi.com/pass/auth",
            "https://test.unlock.update.miui.com/sts",
            "https://test.unlock.update.intl.miui.com/sts",
        ],
    )
    def test_accepts_official_xiaomi_https_hosts(self, url: str) -> None:
        assert validate_url(url) == url

    @pytest.mark.parametrize(
        "bad_url",
        [
            "http://account.xiaomi.com/pass/serviceLogin",
            "http://unlock.update.intl.miui.com/api/v2/nonce",
            "https://evil.example.com/steal",
            "https://account.xiaomi.com.evil.com/pass/serviceLogin",
            "https://unlock.update.miui.com.attacker.net/sts",
            "account.xiaomi.com/pass/serviceLogin",
            "file:///etc/passwd",
            "javascript:alert(1)",
            "ftp://account.xiaomi.com/file",
            "https://user:pass@account.xiaomi.com/pass/serviceLogin",
            "https://account.xiaomi.com:8443/pass/serviceLogin",
            "https://.account.xiaomi.com/pass/serviceLogin",
            "https://account.xiaomi.com/pass\r\nX-Injected: 1",
            "",
            "   ",
            "https:///missing-host",
        ],
    )
    def test_rejects_disallowed_urls(self, bad_url: str) -> None:
        with pytest.raises(SecurityError):
            validate_url(bad_url)


class TestSafeRedirectHandler:
    def test_blocks_redirect_to_non_allowlisted_host(self) -> None:
        handler = SafeRedirectHandler()
        req = urllib.request.Request("https://account.xiaomi.com/pass/serviceLogin")
        with pytest.raises(SecurityError):
            handler.redirect_request(
                req, None, 302, "Found", {}, "https://evil.example.com/phish"
            )

    def test_blocks_downgrade_redirect_to_http(self) -> None:
        handler = SafeRedirectHandler()
        req = urllib.request.Request("https://account.xiaomi.com/pass/serviceLogin")
        with pytest.raises(SecurityError):
            handler.redirect_request(
                req, None, 302, "Found", {}, "http://account.xiaomi.com/pass/serviceLogin"
            )

    def test_allows_redirect_to_official_allowlisted_host_and_strips_cross_origin_cookies(self) -> None:
        handler = SafeRedirectHandler()
        req = urllib.request.Request(
            "https://account.xiaomi.com/pass/serviceLogin",
            headers={
                "Cookie": "passToken=SUPER_SECRET; userId=123",
                "Authorization": "Bearer TOP_SECRET",
            },
        )
        redirected = handler.redirect_request(
            req,
            None,
            302,
            "Found",
            {},
            "https://eu-unlock.update.intl.miui.com/sts?d=abc",
        )
        assert redirected is not None
        assert redirected.full_url == "https://eu-unlock.update.intl.miui.com/sts?d=abc"
        all_hdrs = {k.lower() for k in {**redirected.headers, **redirected.unredirected_hdrs}}
        assert "cookie" not in all_hdrs
        assert "authorization" not in all_hdrs


class TestRedactSensitive:
    def test_masks_tokens_credentials_cookies_and_phones(self) -> None:
        raw = (
            '{"passToken":"PT_SECRET_123","serviceToken":"ST_SECRET_456",'
            '"ssecurity":"SSEC_789","psecurity":"PSEC_000","encryptData":"DEADBEEF99",'
            '"password":"MyPassword!","cookie":"session_cookie_val",'
            '"unlockApi_ph":"PH_VAL","unlockApi_slh":"SLH_VAL",'
            '"phone":"+573001234567"}'
        )
        redacted = redact_sensitive(raw)
        for secret in (
            "PT_SECRET_123",
            "ST_SECRET_456",
            "SSEC_789",
            "PSEC_000",
            "DEADBEEF99",
            "MyPassword!",
            "session_cookie_val",
            "PH_VAL",
            "SLH_VAL",
            "+573001234567",
            "3001234567",
        ):
            assert secret not in redacted
        assert "[REDACTED]" in redacted
        assert "******" in redacted

    def test_masks_cookie_header_style_kv_pairs(self) -> None:
        raw = "passToken=secretPass; serviceToken=secretSvc; ssecurity=secretSsec; psecurity=secretPsec"
        redacted = redact_sensitive(raw)
        for secret in ("secretPass", "secretSvc", "secretSsec", "secretPsec"):
            assert secret not in redacted

    def test_empty_string_returns_empty(self) -> None:
        assert redact_sensitive("") == ""


class TestInputValidators:
    def test_validate_hex_token_accepts_valid_hex(self) -> None:
        assert validate_hex_token("deadbeef") == b"\xde\xad\xbe\xef"
        assert validate_hex_token("  AABB0011  ") == b"\xaa\xbb\x00\x11"

    @pytest.mark.parametrize(
        "bad_hex",
        ["", "   ", "abc", "zzzz", "; rm -rf /", "$(whoami)", "deadbeef; id"],
    )
    def test_validate_hex_token_rejects_invalid_and_injection(self, bad_hex: str) -> None:
        with pytest.raises(SecurityError):
            validate_hex_token(bad_hex)

    def test_validate_product_accepts_valid_codename(self) -> None:
        assert validate_product("fuxi") == "fuxi"
        assert validate_product("redmi_note-12.pro") == "redmi_note-12.pro"

    @pytest.mark.parametrize(
        "bad_product",
        ["", "   ", "-leading-dash", "; rm -rf /", "$(whoami)", "fuxi && id", "a" * 65],
    )
    def test_validate_product_rejects_injection(self, bad_product: str) -> None:
        with pytest.raises(SecurityError):
            validate_product(bad_product)

    def test_validate_device_token_accepts_valid_token(self) -> None:
        token = "VQEBAAABcdef1234+/=._-"
        assert validate_device_token(token) == token

    @pytest.mark.parametrize(
        "bad_token",
        ["", "short", "; rm -rf /", "$(whoami)", "abc def ghi 123", "a" * 513],
    )
    def test_validate_device_token_rejects_injection(self, bad_token: str) -> None:
        with pytest.raises(SecurityError):
            validate_device_token(bad_token)


class TestSecureTempTokenFile:
    def test_permissions_contents_and_cleanup_on_normal_exit(self) -> None:
        payload = b"\x01\x02\x03\x04\xde\xad\xbe\xef"
        created_path: Path | None = None
        created_dir: Path | None = None

        with SecureTempTokenFile(payload) as token_path:
            created_path = token_path
            created_dir = token_path.parent
            assert token_path.exists()
            assert token_path.read_bytes() == payload
            assert stat.S_IMODE(os.stat(created_dir).st_mode) == 0o700
            assert stat.S_IMODE(os.stat(token_path).st_mode) == 0o600

        assert created_path is not None and not created_path.exists()
        assert created_dir is not None and not created_dir.exists()

    def test_cleanup_on_exception(self) -> None:
        payload = b"\xaa\xbb\xcc\xdd"
        created_path: Path | None = None
        created_dir: Path | None = None

        with pytest.raises(RuntimeError, match="boom"):
            with SecureTempTokenFile(payload) as token_path:
                created_path = token_path
                created_dir = token_path.parent
                assert token_path.exists()
                raise RuntimeError("boom")

        assert created_path is not None and not created_path.exists()
        assert created_dir is not None and not created_dir.exists()
