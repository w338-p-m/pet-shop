"""Black-box API smoke test for the 2026-12-11 integration checkpoint.

Start the backend first:
    python -m uvicorn app:app --port 8000

Then run from the backend directory:
    python tests/smoke_api.py
"""

from __future__ import annotations

import json
import os
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
passed = 0


def request(
    method: str,
    path: str,
    body: dict | None = None,
    token: str | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict]:
    def parse_payload(payload: str) -> dict:
        if not payload:
            return {}
        try:
            return json.loads(payload)
        except json.JSONDecodeError:
            # CORS preflight responses are plain text ("OK").
            return {"raw": payload}

    data = None
    request_headers = dict(headers or {})
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        request_headers["Content-Type"] = "application/json"
    if token:
        request_headers["Authorization"] = f"Bearer {token}"

    req = Request(
        BASE_URL + path,
        data=data,
        headers=request_headers,
        method=method,
    )
    try:
        with urlopen(req, timeout=10) as response:
            payload = response.read().decode("utf-8")
            return response.status, parse_payload(payload)
    except HTTPError as error:
        payload = error.read().decode("utf-8")
        return error.code, parse_payload(payload)


def check(condition: bool, message: str) -> None:
    global passed
    if not condition:
        raise AssertionError(message)
    passed += 1
    print(f"PASS {passed:02d}: {message}")


def main() -> None:
    status, health = request("GET", "/api/health")
    check(status == 200 and health["code"] == 0, "health endpoint")

    status, categories = request("GET", "/api/categories")
    category_items = categories.get("data", {}).get("items", [])
    check(status == 200 and len(category_items) >= 1, "category list")

    status, products = request("GET", "/api/products?page=1&size=6")
    product_data = products.get("data", {})
    check(
        status == 200
        and isinstance(product_data.get("items"), list)
        and len(product_data["items"]) <= 6,
        "product pagination",
    )
    check(
        all(item["status"] == 1 for item in product_data["items"]),
        "public list hides inactive products",
    )

    status, filtered = request("GET", "/api/products?category_id=1")
    check(
        status == 200
        and all(
            item["category_id"] == 1
            for item in filtered["data"]["items"]
        ),
        "category filter",
    )

    status, detail = request("GET", "/api/products/1")
    check(
        status == 200
        and isinstance(detail["data"]["price"], int)
        and detail["data"]["category_name"],
        "product detail uses cents and category_id",
    )

    status, missing = request("GET", "/api/products/99999")
    check(status == 404 and missing["data"] is None, "missing product returns 404")

    status, invalid = request("GET", "/api/products/not-a-number")
    check(status == 422 and invalid["code"] == 422, "invalid path returns 422")

    status, wrong_login = request(
        "POST",
        "/api/auth/login",
        {"username": "user1", "password": "wrong-password"},
    )
    check(status == 401, "wrong password returns 401")

    username = f"smoke_{int(time.time() * 1000)}"
    status, registered = request(
        "POST",
        "/api/auth/register",
        {
            "username": username,
            "password": "smoke123",
            "nickname": "联调测试",
        },
    )
    user_token = registered.get("data", {}).get("token")
    check(status == 200 and bool(user_token), "user registration and JWT")

    status, current_user = request(
        "GET",
        "/api/auth/me",
        token=user_token,
    )
    check(
        status == 200 and current_user["data"]["username"] == username,
        "JWT resolves the current user",
    )

    status, unauthenticated = request("GET", "/api/cart")
    check(status == 401, "cart requires login")

    status, first_add = request(
        "POST",
        "/api/cart",
        {"product_id": 1, "quantity": 1},
        token=user_token,
    )
    cart_id = first_add["data"]["items"][0]["id"]
    status, merged = request(
        "POST",
        "/api/cart",
        {"product_id": 1, "quantity": 1},
        token=user_token,
    )
    check(
        status == 200
        and merged["data"]["total"] == 1
        and merged["data"]["total_quantity"] == 2,
        "duplicate cart insert merges quantity",
    )

    status, patched = request(
        "PATCH",
        f"/api/cart/{cart_id}",
        {"quantity": 3},
        token=user_token,
    )
    item = patched["data"]["items"][0]
    check(
        status == 200
        and patched["data"]["total_quantity"] == 3
        and patched["data"]["total_amount"] == item["price"] * 3,
        "cart quantity and total",
    )

    status, stock_before = request("GET", "/api/products/1")
    check(status == 200, "read stock before order")

    status, order = request(
        "POST",
        "/api/orders",
        {
            "receiver_name": "Smoke Receiver",
            "receiver_phone": "13800138000",
            "receiver_address": "Test address 123",
            "remark": "integration checkpoint",
        },
        token=user_token,
    )
    order_data = order.get("data", {})
    check(
        status == 200
        and order_data["status"] == 0
        and order_data["total_amount"] == patched["data"]["total_amount"]
        and len(order_data["order_no"]) > 10,
        "create order skeleton",
    )
    check(
        len(order_data["items"]) == 1
        and order_data["items"][0]["product_name"] == item["product_name"]
        and order_data["items"][0]["quantity"] == 3,
        "order items use product snapshots",
    )

    status, stock_after = request("GET", "/api/products/1")
    check(
        status == 200
        and stock_after["data"]["stock"] == stock_before["data"]["stock"],
        "order skeleton does not deduct stock yet",
    )

    status, deleted = request(
        "DELETE",
        f"/api/cart/{cart_id}",
        token=user_token,
    )
    check(
        status == 200 and deleted["data"]["total"] == 0,
        "delete cart item",
    )

    status, empty_order = request(
        "POST",
        "/api/orders",
        {
            "receiver_name": "Smoke Receiver",
            "receiver_phone": "13800138000",
            "receiver_address": "Test address 123",
        },
        token=user_token,
    )
    check(status == 422, "empty cart cannot create an order")

    status, forbidden = request(
        "GET",
        "/api/admin/products",
        token=user_token,
    )
    check(status == 403, "normal user is forbidden from admin API")

    status, admin_login = request(
        "POST",
        "/api/auth/login",
        {"username": "admin", "password": "secret123"},
    )
    admin_token = admin_login["data"]["token"]
    check(
        status == 200 and admin_login["data"]["user"]["role"] == "admin",
        "admin login",
    )

    status, admin_list = request(
        "GET",
        "/api/admin/products?page=1&size=100",
        token=admin_token,
    )
    check(status == 200 and admin_list["data"]["total"] >= 20, "admin product list")

    status, created = request(
        "POST",
        "/api/admin/products",
        {
            "category_id": 1,
            "name": "Smoke test product",
            "price": 25900,
            "stock": 2,
            "status": 1,
        },
        token=admin_token,
    )
    product_id = created["data"]["id"]
    check(status == 200 and created["data"]["price"] == 25900, "admin create")

    status, updated = request(
        "PUT",
        f"/api/admin/products/{product_id}",
        {
            "category_id": 2,
            "name": "Smoke test updated",
            "price": 19900,
            "stock": 3,
            "status": 1,
        },
        token=admin_token,
    )
    check(
        status == 200
        and updated["data"]["name"] == "Smoke test updated"
        and updated["data"]["price"] == 19900,
        "admin update",
    )

    status, switched = request(
        "PATCH",
        f"/api/admin/products/{product_id}/status",
        {"status": 0},
        token=admin_token,
    )
    check(status == 200 and switched["data"]["status"] == 0, "admin switch status")

    status, deleted_product = request(
        "DELETE",
        f"/api/admin/products/{product_id}",
        token=admin_token,
    )
    check(status == 200 and deleted_product["data"] is None, "admin delete")

    status, cors = request(
        "OPTIONS",
        "/api/products",
        headers={
            "Origin": "http://127.0.0.1:5175",
            "Access-Control-Request-Method": "GET",
        },
    )
    check(status == 200, "Vite 5175 CORS preflight")

    print(f"\nAll {passed} integration checks passed.")


if __name__ == "__main__":
    main()
