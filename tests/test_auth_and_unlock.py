"""Tests for XiaomiAuthClient, parse_xiaomi_json, and XiaomiUnlockClient."""

from __future__ import annotations

import base64
import json
import urllib.parse
from unittest.mock import MagicMock

import pytest

from termux_miunlock.auth import AuthChallenge, AuthError, XiaomiAuthClient, XiaomiSession
from termux_miunlock.crypto import cloud_service_encrypt, compute_client_sign
from termux_miunlock.http_client import HttpResponse, parse_xiaomi_json
from termux_miunlock.security import SecurityError
from termux_miunlock.unlock import XiaomiUnlockClient

TEST_SSECURITY = base64.b64encode(b"0123456789abcdef").decode("ascii")


def _encrypted_http_response(payload: dict) -> HttpResponse:
    body = cloud_service_encrypt(json.dumps(payload), TEST_SSECURITY)
    return HttpResponse(status_code=200, body=body, headers={}, cookies={})


def _make_session(region: str = "global") -> XiaomiSession:
    return XiaomiSession(
        user_id="123456789",
        pass_token="mock_pass_token",
        device_id="wb_11111111-2222-3333-4444-555555555555",
        ssecurity=TEST_SSECURITY,
        service_token="mock_service_token",
        cookies={"userId": "123456789", "serviceToken": "mock_service_token"},
        region=region,
    )


class TestParseXiaomiJson:
    def test_parses_with_and_without_prefix(self) -> None:
        assert parse_xiaomi_json('{"code": 0, "userId": "1"}') == {"code": 0, "userId": "1"}
        assert parse_xiaomi_json('&&&START&&&{"code": 0, "userId": "1"}') == {
            "code": 0,
            "userId": "1",
        }
        assert parse_xiaomi_json('  &&&START&&&  {"ok": true}') == {"ok": True}

    @pytest.mark.parametrize("bad_body", ["not json", "[1, 2, 3]", ""])
    def test_rejects_invalid_or_non_object_json(self, bad_body: str) -> None:
        with pytest.raises(ValueError):
            parse_xiaomi_json(bad_body)


class TestParseSessionPayload:
    def test_extracts_fields_with_explicit_region(self) -> None:
        raw = '&&&START&&&{"userId": 987654, "passToken": "pt_abc", "deviceId": "wb_123", "region": "europe"}'
        uid, pt, dev_id, region = XiaomiAuthClient.parse_session_payload(raw)
        assert uid == "987654"
        assert pt == "pt_abc"
        assert dev_id == "wb_123"
        assert region == "europe"

    def test_detects_region_from_location_url(self) -> None:
        raw = '{"userId": "111", "passToken": "pt_xyz", "location": "https://in-unlock.update.intl.miui.com/sts"}'
        uid, pt, dev_id, region = XiaomiAuthClient.parse_session_payload(raw)
        assert uid == "111"
        assert pt == "pt_xyz"
        assert dev_id is None
        assert region == "india"

    def test_missing_required_fields_raises_auth_error(self) -> None:
        with pytest.raises(AuthError):
            XiaomiAuthClient.parse_session_payload('{"userId": "111"}')


class TestLoginAndStsExchange:
    def test_login_with_international_phone_returns_auth_challenge_on_2fa(self) -> None:
        mock_http = MagicMock()
        notif_url = "https://account.xiaomi.com/identity/authStart?context=abc"
        mock_http.post_form.return_value = HttpResponse(
            status_code=200,
            body=f'&&&START&&&{{"code": 0, "notificationUrl": "{notif_url}"}}',
            headers={},
            cookies={},
        )

        auth = XiaomiAuthClient(mock_http)
        result = auth.login_with_credentials("+57 300 123 4567", "SuperSecret123!")

        assert isinstance(result, AuthChallenge)
        assert result.notification_url == notif_url
        call_kwargs = mock_http.post_form.call_args.kwargs
        assert call_kwargs["data"]["user"] == "+573001234567"
        mock_http.get.assert_not_called()

    def test_login_rejects_untrusted_notification_url(self) -> None:
        mock_http = MagicMock()
        mock_http.post_form.return_value = HttpResponse(
            status_code=200,
            body='&&&START&&&{"code": 0, "notificationUrl": "https://evil.example.com/2fa"}',
            headers={},
            cookies={},
        )

        auth = XiaomiAuthClient(mock_http)
        with pytest.raises(SecurityError):
            auth.login_with_credentials("+57 300 123 4567", "SuperSecret123!")

    def test_exchange_service_token_computes_client_sign_and_detects_region(self) -> None:
        mock_http = MagicMock()
        location = "https://eu-unlock.update.intl.miui.com/sts?d=xyz"
        nonce = "4242424242"
        expected_sign = compute_client_sign(nonce, TEST_SSECURITY)
        expected_sts_url = f"{location}&clientSign={urllib.parse.quote(expected_sign, safe='')}"

        mock_http.get.side_effect = [
            HttpResponse(
                status_code=200,
                body="&&&START&&&"
                + json.dumps(
                    {
                        "ssecurity": TEST_SSECURITY,
                        "nonce": nonce,
                        "location": location,
                    }
                ),
                headers={},
                cookies={},
            ),
            HttpResponse(
                status_code=200,
                body="ok",
                headers={},
                cookies={
                    "serviceToken": "sts_token_value",
                    "unlockApi_ph": "ph_cookie",
                    "unlockApi_slh": "slh_cookie",
                },
            ),
        ]

        auth = XiaomiAuthClient(mock_http)
        session = auth.exchange_service_token(
            user_id="123456789",
            pass_token="pt_secret",
            device_id="wb_test_dev",
        )

        assert session.service_token == "sts_token_value"
        assert session.region == "europe"
        assert session.cookies["userId"] == "123456789"
        assert session.cookies["serviceToken"] == "sts_token_value"
        assert session.cookies["unlockApi_ph"] == "ph_cookie"
        assert session.cookies["unlockApi_slh"] == "slh_cookie"
        assert mock_http.get.call_args_list[1].args[0] == expected_sts_url
        # Secrets must never appear in dataclass repr()
        session_repr = repr(session)
        assert "pt_secret" not in session_repr
        assert "sts_token_value" not in session_repr
        assert TEST_SSECURITY not in session_repr

    def test_region_auto_prefers_server_location_over_phone_prefix(self) -> None:
        mock_http = MagicMock()
        # +7 phone (russia hint), but Xiaomi's STS location is global
        mock_http.post_form.return_value = HttpResponse(
            status_code=200,
            body='&&&START&&&{"code": 0, "userId": "555", "passToken": "pt_555"}',
            headers={},
            cookies={},
        )
        mock_http.get.side_effect = [
            HttpResponse(
                status_code=200,
                body="&&&START&&&"
                + json.dumps(
                    {
                        "ssecurity": TEST_SSECURITY,
                        "nonce": "12345",
                        "location": "https://unlock.update.intl.miui.com/sts?d=abc",
                    }
                ),
                headers={},
                cookies={},
            ),
            HttpResponse(
                status_code=200,
                body="ok",
                headers={},
                cookies={"serviceToken": "st_555"},
            ),
        ]
        auth = XiaomiAuthClient(mock_http)
        session = auth.login_with_credentials("+7 701 123 4567", "Pass123!", preferred_region="auto")
        assert isinstance(session, XiaomiSession)
        assert session.region == "global"


class TestXiaomiUnlockClient:
    def test_request_nonce_success(self) -> None:
        mock_http = MagicMock()
        mock_http.post_form.return_value = _encrypted_http_response(
            {"code": 0, "nonce": "nonce_abc_123"}
        )
        client = XiaomiUnlockClient(mock_http, _make_session())
        assert client.request_nonce() == "nonce_abc_123"

    def test_check_user_info_success_and_error_20041(self) -> None:
        mock_http = MagicMock()
        mock_http.post_form.side_effect = [
            _encrypted_http_response({"code": 0, "nonce": "n1"}),
            _encrypted_http_response({"code": 0, "data": {"shouldApply": False}}),
            _encrypted_http_response({"code": 0, "nonce": "n2"}),
            _encrypted_http_response({"code": 20041, "descEN": "No phone bound"}),
        ]
        client = XiaomiUnlockClient(mock_http, _make_session())

        ok_res = client.check_user_info()
        assert ok_res.allowed is True
        assert ok_res.code == 0

        err_res = client.check_user_info()
        assert err_res.allowed is False
        assert err_res.code == 20041
        assert "account.xiaomi.com" in err_res.message

    def test_check_device_clear_success_and_error_20045(self) -> None:
        mock_http = MagicMock()
        mock_http.post_form.side_effect = [
            _encrypted_http_response({"code": 0, "nonce": "n1"}),
            _encrypted_http_response({"code": 0, "cleanOrLock": 1}),
            _encrypted_http_response({"code": 0, "nonce": "n2"}),
            _encrypted_http_response({"code": 20045, "descEN": "Region mismatch"}),
        ]
        client = XiaomiUnlockClient(mock_http, _make_session())

        ok_res = client.check_device_clear("fuxi")
        assert ok_res.allowed is True
        assert ok_res.code == 0

        err_res = client.check_device_clear("fuxi")
        assert err_res.allowed is False
        assert err_res.code == 20045
        assert "20045" in err_res.message

    def test_request_unlock_token_success(self) -> None:
        mock_http = MagicMock()
        mock_http.post_form.side_effect = [
            _encrypted_http_response({"code": 0, "nonce": "n1"}),
            _encrypted_http_response({"code": 0, "encryptData": "deadbeefcafebabe"}),
        ]
        client = XiaomiUnlockClient(mock_http, _make_session())
        res = client.request_unlock_token("fuxi", "VQEBAAAB12345678")
        assert res.code == 0
        assert res.unlock_token_hex == "deadbeefcafebabe"
        assert res.wait_hours is None

    def test_request_unlock_token_wait_period_20036(self) -> None:
        mock_http = MagicMock()
        mock_http.post_form.side_effect = [
            _encrypted_http_response({"code": 0, "nonce": "n1"}),
            _encrypted_http_response({"code": 20036, "data": {"waitHour": 170}}),
        ]
        client = XiaomiUnlockClient(mock_http, _make_session())
        res = client.request_unlock_token("fuxi", "VQEBAAAB12345678")
        assert res.code == 20036
        assert res.unlock_token_hex is None
        assert res.wait_hours == 170
        assert "7 días y 2 horas" in res.message

    def test_request_unlock_token_not_bound_20031(self) -> None:
        mock_http = MagicMock()
        mock_http.post_form.side_effect = [
            _encrypted_http_response({"code": 0, "nonce": "n1"}),
            _encrypted_http_response({"code": 20031, "descEN": "Device not bound"}),
        ]
        client = XiaomiUnlockClient(mock_http, _make_session())
        res = client.request_unlock_token("fuxi", "VQEBAAAB12345678")
        assert res.code == 20031
        assert res.unlock_token_hex is None
        assert "20031" in res.message
