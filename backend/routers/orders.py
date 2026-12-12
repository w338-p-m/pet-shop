from datetime import datetime, timezone
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database import get_db
from dependencies import get_current_user
from models import Cart as CartModel
from models import Order as OrderModel
from models import OrderItem as OrderItemModel
from models import User
from schemas.common import ApiResponse
from schemas.order import OrderCreateRequest, OrderOut


router = APIRouter(prefix="/api/orders", tags=["订单"])


def generate_order_no() -> str:
    """Generate a readable order number with microsecond uniqueness."""

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    return f"{timestamp}{secrets.token_hex(3).upper()}"


def order_to_dict(order: OrderModel) -> dict:
    """Convert an ORM order and its snapshots to the API response shape."""

    return {
        "id": order.id,
        "order_no": order.order_no,
        "total_amount": order.total_amount,
        "status": order.status,
        "receiver_name": order.receiver_name,
        "receiver_phone": order.receiver_phone,
        "receiver_address": order.receiver_address,
        "remark": order.remark,
        "created_at": order.created_at,
        "paid_at": order.paid_at,
        "items": [
            {
                "product_id": item.product_id,
                "product_name": item.product_name,
                "product_image": item.product_image,
                "price": item.price,
                "quantity": item.quantity,
                "subtotal": item.price * item.quantity,
            }
            for item in order.items
        ],
    }


@router.post("", response_model=ApiResponse[OrderOut])
def create_order(
    payload: OrderCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create an order snapshot from the cart without deducting stock yet."""

    cart_rows = db.scalars(
        select(CartModel)
        .options(joinedload(CartModel.product))
        .where(CartModel.user_id == current_user.id)
        .order_by(CartModel.id),
    ).all()
    if not cart_rows:
        raise HTTPException(status_code=422, detail="购物车为空")

    inactive_product = next(
        (
            row.product.name
            for row in cart_rows
            if row.product.status != 1
        ),
        None,
    )
    if inactive_product is not None:
        raise HTTPException(
            status_code=422,
            detail=f"购物车包含已下架商品：{inactive_product}",
        )

    total_amount = sum(
        row.product.price * row.quantity for row in cart_rows
    )
    order = OrderModel(
        order_no=generate_order_no(),
        user_id=current_user.id,
        total_amount=total_amount,
        status=0,
        receiver_name=payload.receiver_name.strip(),
        receiver_phone=payload.receiver_phone.strip(),
        receiver_address=payload.receiver_address.strip(),
        remark=payload.remark,
    )
    order.items = [
        OrderItemModel(
            product_id=row.product_id,
            product_name=row.product.name,
            product_image=row.product.main_image,
            price=row.product.price,
            quantity=row.quantity,
        )
        for row in cart_rows
    ]

    db.add(order)
    db.commit()
    db.refresh(order)

    return {
        "code": 0,
        "message": "下单成功",
        "data": order_to_dict(order),
    }
