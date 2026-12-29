"""Hardened stdlib HTTPS client for official Xiaomi Mi Unlock endpoints."""

from __future__ import annotations

import http.client
import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from http.cookiejar import CookieJar
from typing import Any, Dict, Optional

from .constants import USER_AGENT
from .security import SecurityError, redact_sensitive, validate_url

XIAOMI_JSON_PREFIX = "&&&START&&&"
MAX_RESPONSE_BYTES = 1024 * 1024  # 1 MiB cap on HTTP response bodies


class HttpError(RuntimeError):
    """Raised when an HTTPS transport or protocol error occurs."""


@dataclass(frozen=True)
class HttpResponse:
    """Immutable HTTP response container."""

    status_code: int
    body: str
    headers: Dict[str, str]
    cookies: Dict[str, str]


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Redirect handler that enforces the strict Xiaomi/MIUI HTTPS host allowlist on every hop."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> Optional[urllib.request.Request]:
        resolved_url = urllib.parse.urljoin(req.full_url, newurl)
        validated_url = validate_url(resolved_url)
        new_req = super().redirect_request(req, fp, code, msg, headers, validated_url)
        if new_req is not None:
            orig_parsed = urllib.parse.urlparse(req.full_url)
            new_parsed = urllib.parse.urlparse(validated_url)
            orig_origin = ((orig_parsed.hostname or "").lower(), orig_parsed.port)
            new_origin = ((new_parsed.hostname or "").lower(), new_parsed.port)
            if orig_origin != new_origin:
                for header_map in (new_req.headers, new_req.unredirected_hdrs):
                    for key in list(header_map.keys()):
                        if key.lower() in ("cookie", "authorization"):
                            del header_map[key]
        return new_req


def parse_xiaomi_json(body: str) -> Dict[str, Any]:
    """Safely parse Xiaomi JSON responses, stripping the leading `&&&START&&&` prefix if present."""
    if not isinstance(body, str):
        raise ValueError("Response body must be a string.")

    cleaned = body.lstrip()
    if cleaned.startswith(XIAOMI_JSON_PREFIX):
        cleaned = cleaned[len(XIAOMI_JSON_PREFIX) :].lstrip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON payload from Xiaomi endpoint: {exc.msg}") from exc

    if not isinstance(parsed, dict):
        raise ValueError("Expected a JSON object from Xiaomi endpoint.")
    return parsed


class XiaomiHttpClient:
    """Minimal, audited HTTPS client using Python's standard library only."""

    def __init__(self, timeout: int = 20, user_agent: str = USER_AGENT) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be a positive integer.")
        self.timeout = timeout
        self.user_agent = user_agent
        self.cookie_jar = CookieJar()

        ssl_context = ssl.create_default_context()
        ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
        ssl_context.check_hostname = True
        ssl_context.verify_mode = ssl.CERT_REQUIRED

        self._opener = urllib.request.build_opener(
            SafeRedirectHandler(),
            urllib.request.HTTPSHandler(context=ssl_context),
            urllib.request.HTTPCookieProcessor(self.cookie_jar),
        )

    def _collect_cookies(self, extra_headers: Optional[Any] = None) -> Dict[str, str]:
        """Collect cookies from the session cookie jar and optional response Set-Cookie headers."""
        collected: Dict[str, str] = {}
        for cookie in self.cookie_jar:
            collected[cookie.name] = cookie.value

        if extra_headers is not None and hasattr(extra_headers, "get_all"):
            set_cookies = extra_headers.get_all("Set-Cookie") or []
            for header_val in set_cookies:
                pair = header_val.split(";", 1)[0].strip()
                if "=" in pair:
                    name, value = pair.split("=", 1)
                    collected[name.strip()] = value.strip()
        return collected

    def _build_headers(
        self,
        headers: Optional[Dict[str, str]] = None,
        cookies: Optional[Dict[str, str]] = None,
    ) -> Dict[str, str]:
        merged: Dict[str, str] = {"User-Agent": self.user_agent}
        if headers:
            merged.update(headers)
        if cookies:
            cookie_header = "; ".join(f"{k}={v}" for k, v in cookies.items())
            existing = merged.get("Cookie")
            merged["Cookie"] = f"{existing}; {cookie_header}" if existing else cookie_header
        return merged

    def _send(self, request: urllib.request.Request) -> HttpResponse:
        validate_url(request.full_url)
        try:
            with self._opener.open(request, timeout=self.timeout) as resp:
                raw_bytes = resp.read(MAX_RESPONSE_BYTES)
                body = raw_bytes.decode("utf-8", errors="replace")
                resp_headers = {k: v for k, v in resp.headers.items()}
                resp_cookies = self._collect_cookies(resp.headers)
                return HttpResponse(
                    status_code=int(getattr(resp, "status", resp.getcode())),
                    body=body,
                    headers=resp_headers,
                    cookies=resp_cookies,
                )
        except SecurityError:
            raise
        except urllib.error.HTTPError as exc:
            raw_bytes = exc.read(MAX_RESPONSE_BYTES) if exc.fp is not None else b""
            body = raw_bytes.decode("utf-8", errors="replace")
            resp_headers = {k: v for k, v in exc.headers.items()} if exc.headers else {}
            resp_cookies = self._collect_cookies(exc.headers)
            return HttpResponse(
                status_code=int(exc.code),
                body=body,
                headers=resp_headers,
                cookies=resp_cookies,
            )
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, SecurityError):
                raise exc.reason
            raise HttpError(
                f"HTTPS request failed: {redact_sensitive(str(exc.reason))}"
            ) from exc
        except (TimeoutError, OSError, http.client.HTTPException) as exc:
            raise HttpError(
                f"HTTPS request failed: {redact_sensitive(str(exc))}"
            ) from exc

    def get(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        cookies: Optional[Dict[str, str]] = None,
    ) -> HttpResponse:
        """Perform a validated HTTPS GET request."""
        validated_url = validate_url(url)
        req_headers = self._build_headers(headers=headers, cookies=cookies)
        request = urllib.request.Request(validated_url, headers=req_headers, method="GET")
        return self._send(request)

    def post_form(
        self,
        url: str,
        data: Dict[str, str],
        headers: Optional[Dict[str, str]] = None,
        cookies: Optional[Dict[str, str]] = None,
    ) -> HttpResponse:
        """Perform a validated HTTPS POST request with application/x-www-form-urlencoded payload."""
        validated_url = validate_url(url)
        encoded_body = urllib.parse.urlencode(data).encode("utf-8")
        req_headers = self._build_headers(headers=headers, cookies=cookies)
        if not any(k.lower() == "content-type" for k in req_headers):
            req_headers["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
        request = urllib.request.Request(
            validated_url,
            data=encoded_body,
            headers=req_headers,
            method="POST",
        )
        return self._send(request)
