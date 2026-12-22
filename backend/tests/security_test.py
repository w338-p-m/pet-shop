"""Security checks for uploads, CORS, and password hashing."""

from __future__ import annotations

import json
import os
import sys
from contextlib import suppress
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

from PIL import Image


BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from security import hash_password, verify_password


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
UPLOAD_DIR = BACKEND_DIR / "uploads"
passed = 0


def check(condition: bool, message: str) -> None:
    global passed
    if not condition:
        raise AssertionError(message)
    passed += 1
    print(f"PASS {passed:02d}: {message}")


def request(
    method: str,
    path: str,
    body: bytes | dict | None = None,
    content_type: str | None = None,
    token: str | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict, dict[str, str]]:
    request_headers = dict(headers or {})
    if isinstance(body, dict):
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        request_headers["Content-Type"] = "application/json"
    else:
        payload = body
        if content_type:
            request_headers["Content-Type"] = content_type
    if token:
        request_headers["Authorization"] = f"Bearer {token}"

    req = Request(BASE_URL + path, data=payload, headers=request_headers, method=method)
    try:
        with urlopen(req, timeout=10) as response:
            raw = response.read()
            response_headers = {key.lower(): value for key, value in response.headers.items()}
            if raw.startswith(b"{") or b'"code"' in raw[:100]:
                parsed = json.loads(raw.decode("utf-8"))
            else:
                parsed = {}
            return response.status, parsed, response_headers
    except HTTPError as error:
        raw = error.read()
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            parsed = {}
        response_headers = {key.lower(): value for key, value in error.headers.items()}
        return error.code, parsed, response_headers


def multipart_file(filename: str, content_type: str, content: bytes):
    boundary = f"----CodexBoundary{uuid4().hex}"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("utf-8")
    return body, f"multipart/form-data; boundary={boundary}"


def png_bytes() -> bytes:
    output = BytesIO()
    Image.new("RGB", (2, 2), color=(120, 180, 240)).save(output, format="PNG")
    return output.getvalue()


def main() -> None:
    password_hash = hash_password("Security123")
    check(
        password_hash != "Security123"
        and password_hash.startswith("$2")
        and verify_password("Security123", password_hash)
        and not verify_password("wrong", password_hash),
        "passwords use bcrypt and never match plaintext",
    )

    status, admin_login, _ = request(
        "POST",
        "/api/auth/login",
        {"username": "admin", "password": "secret123"},
    )
    admin_token = admin_login["data"]["token"]
    check(status == 200 and admin_login["data"]["user"]["role"] == "admin", "admin login")
    status, user_login, _ = request(
        "POST",
        "/api/auth/login",
        {"username": "user1", "password": "pass123"},
    )
    user_token = user_login["data"]["token"]

    valid_png = png_bytes()

    body, content_type = multipart_file("sample.png", "image/png", valid_png)
    status, payload, _ = request("POST", "/api/upload", body, content_type)
    check(status == 401 and payload.get("code") == 401, "upload requires login")

    body, content_type = multipart_file("sample.png", "image/png", valid_png)
    status, payload, _ = request(
        "POST",
        "/api/upload",
        body,
        content_type,
        token=user_token,
    )
    check(status == 403 and payload.get("code") == 403, "normal user cannot upload")

    body, content_type = multipart_file("fake.png", "image/png", b"not an image")
    status, payload, _ = request(
        "POST",
        "/api/upload",
        body,
        content_type,
        token=admin_token,
    )
    check(status == 422, "spoofed image content is rejected")

    body, content_type = multipart_file("payload.exe", "image/png", valid_png)
    status, payload, _ = request(
        "POST",
        "/api/upload",
        body,
        content_type,
        token=admin_token,
    )
    check(status == 422, "disallowed file extension is rejected")

    oversized = valid_png + b"x" * (2 * 1024 * 1024)
    body, content_type = multipart_file("large.png", "image/png", oversized)
    status, payload, _ = request(
        "POST",
        "/api/upload",
        body,
        content_type,
        token=admin_token,
    )
    check(status == 422, "upload larger than 2 MB is rejected")

    uploaded_path: Path | None = None
    try:
        body, content_type = multipart_file("sample.png", "image/png", valid_png)
        status, payload, _ = request(
            "POST",
            "/api/upload",
            body,
            content_type,
            token=admin_token,
        )
        uploaded_url = payload.get("data", {}).get("url", "")
        check(
            status == 200
            and payload.get("code") == 0
            and uploaded_url.startswith("/uploads/")
            and uploaded_url.endswith(".png"),
            "valid PNG upload returns a randomized URL",
        )
        uploaded_path = UPLOAD_DIR / Path(uploaded_url).name
        status, _, headers = request("GET", uploaded_url)
        check(
            status == 200 and headers.get("content-type", "").startswith("image/png"),
            "uploaded image is served safely from /uploads",
        )
    finally:
        if uploaded_path is not None:
            with suppress(OSError):
                uploaded_path.unlink(missing_ok=True)

    status, _, headers = request(
        "OPTIONS",
        "/api/products",
        headers={
            "Origin": "https://evil.example.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    check(
        status in {400, 403} and "access-control-allow-origin" not in headers,
        "CORS rejects origins outside the whitelist",
    )

    status, _, headers = request(
        "OPTIONS",
        "/api/products",
        headers={
            "Origin": "http://127.0.0.1:5175",
            "Access-Control-Request-Method": "GET",
        },
    )
    check(
        status == 200
        and headers.get("access-control-allow-origin") == "http://127.0.0.1:5175",
        "CORS allows the configured frontend origin",
    )

    print(f"\nAll {passed} security checks passed.")


if __name__ == "__main__":
    main()
