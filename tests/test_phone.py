"""Tests for termux_miunlock.phone (ITU-T E.164 normalization & privacy masking)."""

from __future__ import annotations

import pytest

from termux_miunlock.phone import format_phone_registration_guide, normalize_e164_phone


class TestNormalizeE164Phone:
    @pytest.mark.parametrize(
        ("raw", "country_code", "expected_e164", "expected_cc", "expected_region"),
        [
            ("+57 300 123 4567", None, "+573001234567", "57", "global"),
            ("+52 (55) 1234-5678", None, "+525512345678", "52", "global"),
            ("+34 600-123-456", None, "+34600123456", "34", "europe"),
            ("+1-415-555-0199", None, "+14155550199", "1", "global"),
            ("008613800138000", None, "+8613800138000", "86", "china"),
            ("+91 9876543210", None, "+919876543210", "91", "india"),
            ("+7 912 345 67 89", None, "+79123456789", "7", "russia"),
            ("+234 803 123 4567", None, "+2348031234567", "234", "global"),
            ("+380 50 123 4567", None, "+380501234567", "380", "global"),
            ("+212 612 345 678", None, "+212612345678", "212", "global"),
            ("+998 90 123 4567", None, "+998901234567", "998", "global"),
            ("300 123 4567", "57", "+573001234567", "57", "global"),
            ("0300 123 4567", "57", "+573001234567", "57", "global"),
            ("600-123-456", "+34", "+34600123456", "34", "europe"),
        ],
    )
    def test_valid_international_numbers(
        self,
        raw: str,
        country_code: str | None,
        expected_e164: str,
        expected_cc: str,
        expected_region: str,
    ) -> None:
        phone = normalize_e164_phone(raw, country_code=country_code)
        assert phone.e164 == expected_e164
        assert phone.country_code == expected_cc
        assert phone.suggested_region == expected_region
        assert phone.e164 == f"+{phone.country_code}{phone.national_number}"

    @pytest.mark.parametrize(
        ("raw", "country_code"),
        [
            ("", None),
            ("   ", None),
            ("+12345", None),  # too short (< 7 digits)
            ("+1234567890123456", None),  # too long (> 15 digits)
            ("+0123456789", None),  # leading zero country code
            ("3001234567", None),  # missing '+' without country_code
            ("3001234567", "057"),  # invalid leading zero country_code
            ("3001234567", "1234"),  # country_code > 3 digits
            ("+57abc123456", None),  # non-digits
        ],
    )
    def test_invalid_numbers_raise_value_error(
        self, raw: str, country_code: str | None
    ) -> None:
        with pytest.raises(ValueError):
            normalize_e164_phone(raw, country_code=country_code)

    def test_masked_never_exposes_full_number(self) -> None:
        phone = normalize_e164_phone("+57 300 123 4567")
        masked = phone.masked
        assert masked != phone.e164
        assert phone.national_number not in masked
        assert masked.startswith("+57")
        assert masked.endswith("67")
        assert "*" in masked

    def test_registration_guide_contains_official_urls(self) -> None:
        phone = normalize_e164_phone("+57 300 123 4567")
        guide = format_phone_registration_guide(phone)
        assert "https://account.xiaomi.com/pass/register" in guide
        assert "https://account.xiaomi.com/pass/auth/security/home" in guide
        assert "+57" in guide
