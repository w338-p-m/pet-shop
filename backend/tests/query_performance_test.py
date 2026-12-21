"""Verify index-backed queries and constant query counts (N+1 guard)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from sqlalchemy import event, inspect, select, text


BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

with tempfile.TemporaryDirectory() as temporary_directory:
    database_path = Path(temporary_directory) / "performance.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{database_path.as_posix()}"

    from database import SessionLocal, engine
    from models import Cart, Order, OrderItem, Product, User
    from routers.admin_orders import list_admin_orders
    from routers.cart import cart_response
    from routers.orders import list_orders
    from routers.products import list_products
    from seed import init_database

    init_database()
    statements: list[str] = []

    def capture_sql(connection, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    event.listen(engine, "before_cursor_execute", capture_sql)

    def query_count(callback) -> int:
        statements.clear()
        callback()
        return len(statements)

    inspector = inspect(engine)
    assert "ix_products_status_category_id" in {
        index["name"] for index in inspector.get_indexes("products")
    }
    assert "ix_orders_user_status" in {
        index["name"] for index in inspector.get_indexes("orders")
    }
    assert "ix_orders_status_id" in {
        index["name"] for index in inspector.get_indexes("orders")
    }
    with engine.connect() as connection:
        product_plan = str(
            connection.execute(
                text(
                    "EXPLAIN QUERY PLAN "
                    "SELECT * FROM products "
                    "WHERE status=1 AND category_id=1"
                )
            ).all()
        )
        user_order_plan = str(
            connection.execute(
                text(
                    "EXPLAIN QUERY PLAN "
                    "SELECT * FROM orders "
                    "WHERE user_id=2 AND status=0 ORDER BY id DESC"
                )
            ).all()
        )
        admin_order_plan = str(
            connection.execute(
                text(
                    "EXPLAIN QUERY PLAN "
                    "SELECT * FROM orders "
                    "WHERE status=1 ORDER BY id DESC"
                )
            ).all()
        )
    assert "ix_products_status_category_id" in product_plan
    assert "ix_orders_user_status" in user_order_plan
    assert "ix_orders_status_id" in admin_order_plan

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.username == "user1"))
        assert user is not None

        product_queries = query_count(
            lambda: list_products(
                page=1,
                size=10,
                category_id=None,
                keyword=None,
                db=db,
            )
        )
        assert product_queries == 2, product_queries

        for product_id in (1, 2, 3):
            db.add(
                Cart(
                    user_id=user.id,
                    product_id=product_id,
                    quantity=1,
                )
            )
        db.commit()
        cart_queries = query_count(lambda: cart_response(db, user.id))
        assert cart_queries == 1, cart_queries

        db.execute(Cart.__table__.delete().where(Cart.user_id == user.id))
        order = Order(
            order_no="PERFORMANCE-TEST-001",
            user_id=user.id,
            total_amount=30000,
            status=1,
            receiver_name="Query Test",
            receiver_phone="13800138000",
            receiver_address="Performance Test Address",
        )
        order.items = [
            OrderItem(
                product_id=product_id,
                product_name=f"Product {product_id}",
                price=10000,
                quantity=1,
            )
            for product_id in (1, 2, 3)
        ]
        db.add(order)
        db.commit()

        user_order_queries = query_count(
            lambda: list_orders(
                status=None,
                page=1,
                size=10,
                current_user=user,
                db=db,
            )
        )
        assert user_order_queries == 3, user_order_queries

        admin_order_queries = query_count(
            lambda: list_admin_orders(
                status=None,
                page=1,
                size=10,
                db=db,
                current_admin=user,
            )
        )
        assert admin_order_queries == 3, admin_order_queries

    engine.dispose()
    print(
        "PASS indexes and query counts:",
        f"products={product_queries}",
        f"cart={cart_queries}",
        f"orders={user_order_queries}",
        f"admin_orders={admin_order_queries}",
    )
