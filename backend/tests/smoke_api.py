"""Black-box API smoke test for the current backend integration contract.

Start the backend first:
    python -m uvicorn app:app --port 8000

Then run from the backend directory:
    python tests/smoke_api.py
"""

from __future__ import annotations

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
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
    raw_body: str | None = None,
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
    if raw_body is not None:
        data = raw_body.encode("utf-8")
        request_headers["Content-Type"] = "application/json"
    elif body is not None:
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


def check_error(
    status: int,
    payload: dict,
    expected_status: int,
    message: str,
) -> None:
    """Check both the HTTP status and the shared error envelope."""

    check(
        status == expected_status
        and payload.get("code") == expected_status
        and isinstance(payload.get("message"), str)
        and "data" in payload,
        message,
    )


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

    status, invalid_page = request("GET", "/api/products?page=0")
    check_error(
        status,
        invalid_page,
        422,
        "invalid pagination returns unified 422 envelope",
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

    status, no_result = request(
        "GET",
        "/api/products?keyword=definitely-no-such-product",
    )
    check(
        status == 200
        and no_result["data"]["items"] == []
        and no_result["data"]["total"] == 0,
        "empty search result returns an empty list",
    )

    status, detail = request("GET", "/api/products/1")
    check(
        status == 200
        and isinstance(detail["data"]["price"], int)
        and detail["data"]["category_name"],
        "product detail uses cents and category_id",
    )

    status, missing = request("GET", "/api/products/99999")
    check_error(status, missing, 404, "missing product returns 404 envelope")

    status, invalid = request("GET", "/api/products/not-a-number")
    check_error(status, invalid, 422, "invalid path returns 422 envelope")
    check(
        invalid["data"]["errors"][0]["field"] == "id",
        "validation error identifies the path field",
    )

    status, wrong_login = request(
        "POST",
        "/api/auth/login",
        {"username": "user1", "password": "wrong-password"},
    )
    check_error(status, wrong_login, 401, "wrong password returns 401 envelope")

    status, malformed_json = request(
        "POST",
        "/api/auth/login",
        raw_body='{"username":',
    )
    check_error(
        status,
        malformed_json,
        422,
        "malformed JSON returns unified 422 envelope",
    )
    check(
        malformed_json["data"]["errors"][0]["field"] == "body",
        "malformed JSON reports body as the error field",
    )

    status, invalid_token = request(
        "GET",
        "/api/auth/me",
        token="not-a-valid-jwt",
    )
    check_error(status, invalid_token, 401, "invalid token returns 401 envelope")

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

    status, duplicate_register = request(
        "POST",
        "/api/auth/register",
        {
            "username": username,
            "password": "smoke123",
            "nickname": "重复用户",
        },
    )
    check_error(
        status,
        duplicate_register,
        422,
        "duplicate registration returns 422 envelope",
    )

    status, current_user = request(
        "GET",
        "/api/auth/me",
        token=user_token,
    )
    check(
        status == 200 and current_user["data"]["username"] == username,
        "JWT resolves the current user",
    )

    status, updated_profile = request(
        "PATCH",
        "/api/auth/me",
        {"nickname": "Updated Smoke User", "phone": "13900139000"},
        token=user_token,
    )
    check(
        status == 200
        and updated_profile["data"]["nickname"] == "Updated Smoke User"
        and updated_profile["data"]["phone"] == "13900139000",
        "user updates own profile",
    )
    status, forbidden_role_update = request(
        "PATCH",
        "/api/auth/me",
        {"role": "admin"},
        token=user_token,
    )
    check(
        status == 422 and forbidden_role_update.get("code") == 422,
        "profile update rejects protected role fields",
    )

    status, unauthenticated = request("GET", "/api/cart")
    check(status == 401, "cart requires login")

    status, unauthenticated_orders = request("GET", "/api/orders")
    check_error(
        status,
        unauthenticated_orders,
        401,
        "order list requires login",
    )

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
        "create order in database transaction",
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
        and stock_after["data"]["stock"]
        == stock_before["data"]["stock"] - 3,
        "order transaction deducts stock",
    )

    status, cart_after_order = request(
        "GET",
        "/api/cart",
        token=user_token,
    )
    check(
        status == 200 and cart_after_order["data"]["total"] == 0,
        "successful order clears the cart",
    )

    status, order_list = request(
        "GET",
        "/api/orders?status=0",
        token=user_token,
    )
    check(
        status == 200
        and order_list["data"]["total"] >= 1
        and any(
            listed["id"] == order_data["id"]
            for listed in order_list["data"]["items"]
        ),
        "pending order appears in the user's order list",
    )

    status, order_detail = request(
        "GET",
        f"/api/orders/{order_data['id']}",
        token=user_token,
    )
    check(
        status == 200
        and order_detail["data"]["order_no"] == order_data["order_no"],
        "order detail",
    )

    status, missing_order = request(
        "GET",
        "/api/orders/999999",
        token=user_token,
    )
    check_error(status, missing_order, 404, "missing order returns 404")

    other_login = request(
        "POST",
        "/api/auth/login",
        {"username": "user1", "password": "pass123"},
    )[1]
    other_token = other_login["data"]["token"]
    status, forbidden_order = request(
        "GET",
        f"/api/orders/{order_data['id']}",
        token=other_token,
    )
    check(status == 403, "user cannot read another user's order")

    status, forbidden_cancel = request(
        "POST",
        f"/api/orders/{order_data['id']}/cancel",
        token=other_token,
    )
    check_error(
        status,
        forbidden_cancel,
        403,
        "user cannot cancel another user's order",
    )

    status, cancelled = request(
        "POST",
        f"/api/orders/{order_data['id']}/cancel",
        token=user_token,
    )
    check(
        status == 200 and cancelled["data"]["status"] == 4,
        "pending order can be cancelled",
    )

    status, stock_restored = request("GET", "/api/products/1")
    check(
        status == 200
        and stock_restored["data"]["stock"] == stock_before["data"]["stock"]
        and stock_restored["data"]["sales"] == stock_before["data"]["sales"],
        "cancel restores stock and sales",
    )

    status, pay_cancelled = request(
        "POST",
        f"/api/orders/{order_data['id']}/pay",
        token=user_token,
    )
    check_error(
        status,
        pay_cancelled,
        422,
        "cancelled order cannot be paid",
    )

    status, cancel_again = request(
        "POST",
        f"/api/orders/{order_data['id']}/cancel",
        token=user_token,
    )
    check(status == 422, "cancelled order cannot be cancelled again")

    request(
        "POST",
        "/api/cart",
        {"product_id": 1, "quantity": 1},
        token=user_token,
    )
    status, pay_order = request(
        "POST",
        "/api/orders",
        {
            "receiver_name": "Paid Receiver",
            "receiver_phone": "13800138000",
            "receiver_address": "Test address 321",
        },
        token=user_token,
    )
    paid_order_id = pay_order["data"]["id"]
    status, paid = request(
        "POST",
        f"/api/orders/{paid_order_id}/pay",
        token=user_token,
    )
    check(
        status == 200
        and paid["data"]["status"] == 1
        and paid["data"]["paid_at"].endswith("Z"),
        "simulated payment sets paid status and UTC paid_at",
    )

    status, paid_list = request(
        "GET",
        "/api/orders?status=1",
        token=user_token,
    )
    check(
        status == 200
        and any(
            listed["id"] == paid_order_id
            for listed in paid_list["data"]["items"]
        ),
        "paid order appears in status filter",
    )

    status, pay_again = request(
        "POST",
        f"/api/orders/{paid_order_id}/pay",
        token=user_token,
    )
    check(status == 422, "paid order cannot be paid again")

    status, cancel_paid = request(
        "POST",
        f"/api/orders/{paid_order_id}/cancel",
        token=user_token,
    )
    check(status == 422, "paid order cannot be cancelled")

    status, forbidden_pay = request(
        "POST",
        f"/api/orders/{paid_order_id}/pay",
        token=other_token,
    )
    check(status == 403, "user cannot pay another user's order")

    status, missing_pay = request(
        "POST",
        "/api/orders/999999/pay",
        token=user_token,
    )
    check_error(status, missing_pay, 404, "paying a missing order returns 404")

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

    status, unauthenticated_admin = request(
        "GET",
        "/api/admin/products",
    )
    check_error(
        status,
        unauthenticated_admin,
        401,
        "admin API requires login",
    )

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

    status, forbidden_admin_orders = request(
        "GET",
        "/api/admin/orders",
        token=user_token,
    )
    check_error(
        status,
        forbidden_admin_orders,
        403,
        "normal user cannot list all orders",
    )

    status, admin_paid_orders = request(
        "GET",
        "/api/admin/orders?status=1",
        token=admin_token,
    )
    check(
        status == 200
        and any(
            listed["id"] == paid_order_id
            for listed in admin_paid_orders["data"]["items"]
        ),
        "admin sees paid order with customer identity",
    )

    status, forbidden_ship = request(
        "POST",
        f"/api/admin/orders/{paid_order_id}/ship",
        token=user_token,
    )
    check_error(
        status,
        forbidden_ship,
        403,
        "normal user cannot ship an order",
    )

    status, shipped = request(
        "POST",
        f"/api/admin/orders/{paid_order_id}/ship",
        token=admin_token,
    )
    check(
        status == 200
        and shipped["data"]["status"] == 2
        and shipped["data"]["username"] == username,
        "admin ships a paid order",
    )

    status, user_sees_shipped = request(
        "GET",
        f"/api/orders/{paid_order_id}",
        token=user_token,
    )
    check(
        status == 200 and user_sees_shipped["data"]["status"] == 2,
        "customer sees shipped status",
    )

    status, shipped_again = request(
        "POST",
        f"/api/admin/orders/{paid_order_id}/ship",
        token=admin_token,
    )
    check_error(
        status,
        shipped_again,
        422,
        "shipped order cannot be shipped again",
    )

    status, shipped_list = request(
        "GET",
        "/api/admin/orders?status=2",
        token=admin_token,
    )
    check(
        status == 200
        and any(
            listed["id"] == paid_order_id
            for listed in shipped_list["data"]["items"]
        ),
        "shipped order appears in admin status filter",
    )

    status, admin_users = request(
        "GET",
        "/api/admin/users?page=1&size=100",
        token=admin_token,
    )
    check(
        status == 200
        and admin_users["data"]["total"] >= 3
        and all(
            "password_hash" not in user
            for user in admin_users["data"]["items"]
        ),
        "read-only admin user list hides password hashes",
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
            "stock": 1,
            "status": 1,
        },
        token=admin_token,
    )
    product_id = created["data"]["id"]
    check(status == 200 and created["data"]["price"] == 25900, "admin create")

    second_username = f"smoke_b_{int(time.time() * 1000)}"
    status, second_registered = request(
        "POST",
        "/api/auth/register",
        {
            "username": second_username,
            "password": "smoke123",
            "nickname": "并发测试",
        },
    )
    second_token = second_registered["data"]["token"]
    request(
        "POST",
        "/api/cart",
        {"product_id": product_id, "quantity": 1},
        token=user_token,
    )
    request(
        "POST",
        "/api/cart",
        {"product_id": product_id, "quantity": 1},
        token=second_token,
    )

    order_body = {
        "receiver_name": "Race Receiver",
        "receiver_phone": "13800138000",
        "receiver_address": "Test address 456",
    }
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(
                request,
                "POST",
                "/api/orders",
                order_body,
                token,
            )
            for token in (user_token, second_token)
        ]
        race_results = [future.result() for future in futures]
    race_statuses = sorted(status for status, _ in race_results)
    check(
        race_statuses == [200, 422],
        "two concurrent buyers cannot oversell the last item",
    )

    status, raced_product = request("GET", f"/api/products/{product_id}")
    check(
        status == 200 and raced_product["data"]["stock"] == 0,
        "last item stock reaches zero",
    )

    status_first, first_cart = request(
        "GET",
        "/api/cart",
        token=user_token,
    )
    status_second, second_cart = request(
        "GET",
        "/api/cart",
        token=second_token,
    )
    check(
        status_first == 200
        and status_second == 200
        and first_cart["data"]["total_quantity"]
        + second_cart["data"]["total_quantity"]
        == 1,
        "failed order keeps its cart for retry",
    )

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

    rollback_username = f"smoke_r_{int(time.time() * 1000)}"
    status, rollback_registered = request(
        "POST",
        "/api/auth/register",
        {
            "username": rollback_username,
            "password": "smoke123",
            "nickname": "回滚测试",
        },
    )
    rollback_token = rollback_registered["data"]["token"]

    rollback_products = []
    for name, price in (("Rollback A", 1000), ("Rollback B", 2000)):
        _, rollback_created = request(
            "POST",
            "/api/admin/products",
            {
                "category_id": 1,
                "name": name,
                "price": price,
                "stock": 5,
                "status": 1,
            },
            token=admin_token,
        )
        rollback_products.append(rollback_created["data"]["id"])

    for rollback_product_id in rollback_products:
        request(
            "POST",
            "/api/cart",
            {"product_id": rollback_product_id, "quantity": 2},
            token=rollback_token,
        )

    request(
        "PUT",
        f"/api/admin/products/{rollback_products[1]}",
        {
            "category_id": 1,
            "name": "Rollback B",
            "price": 2000,
            "stock": 1,
            "status": 1,
        },
        token=admin_token,
    )
    status, rollback_order = request(
        "POST",
        "/api/orders",
        {
            "receiver_name": "Rollback Receiver",
            "receiver_phone": "13800138000",
            "receiver_address": "Test address 789",
        },
        token=rollback_token,
    )
    check(status == 422, "multi-item order fails when one stock is insufficient")

    _, rollback_first = request(
        "GET",
        f"/api/products/{rollback_products[0]}",
    )
    _, rollback_second = request(
        "GET",
        f"/api/products/{rollback_products[1]}",
    )
    check(
        rollback_first["data"]["stock"] == 5
        and rollback_second["data"]["stock"] == 1,
        "failed multi-item order rolls back earlier stock update",
    )

    _, rollback_cart = request(
        "GET",
        "/api/cart",
        token=rollback_token,
    )
    check(
        rollback_cart["data"]["total"] == 2,
        "failed order keeps all cart items",
    )

    for rollback_product_id in rollback_products:
        request(
            "DELETE",
            f"/api/admin/products/{rollback_product_id}",
            token=admin_token,
        )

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
