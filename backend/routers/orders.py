from datetime import datetime, timezone
import secrets

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session, joinedload, selectinload

from database import get_db
from dependencies import get_current_user
from models import Cart as CartModel
from models import Order as OrderModel
from models import OrderItem as OrderItemModel
from models import Product as ProductModel
from models import User
from order_states import OrderStatus, transition_order
from schemas.common import ApiResponse, ListData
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


def find_owned_order(
    db: Session,
    order_id: int,
    user_id: int,
) -> OrderModel:
    """Find an order, returning 403 if it exists but belongs to someone else."""

    order = db.scalar(
        select(OrderModel)
        .options(selectinload(OrderModel.items))
        .where(OrderModel.id == order_id),
    )
    if order is None:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.user_id != user_id:
        raise HTTPException(status_code=403, detail="无权访问该订单")
    return order


@router.get("", response_model=ApiResponse[ListData[OrderOut]])
def list_orders(
    status: int | None = Query(default=None, ge=0, le=4),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return the current user's order list in newest-first order."""

    conditions = [OrderModel.user_id == current_user.id]
    if status is not None:
        conditions.append(OrderModel.status == status)

    total = db.scalar(
        select(func.count(OrderModel.id)).where(*conditions),
    ) or 0
    orders = db.scalars(
        select(OrderModel)
        .options(selectinload(OrderModel.items))
        .where(*conditions)
        .order_by(OrderModel.id.desc())
        .offset((page - 1) * size)
        .limit(size),
    ).all()

    return {
        "code": 0,
        "message": "success",
        "data": {
            "items": [order_to_dict(order) for order in orders],
            "total": total,
            "page": page,
            "size": size,
        },
    }


@router.get("/{id}", response_model=ApiResponse[OrderOut])
def get_order(
    id: int = Path(ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return one order only when it belongs to the current user."""

    order = find_owned_order(db, id, current_user.id)
    return {
        "code": 0,
        "message": "success",
        "data": order_to_dict(order),
    }


@router.post("", response_model=ApiResponse[OrderOut])
def create_order(
    payload: OrderCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create an order and deduct stock inside one database transaction."""

    try:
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

        # Each update is conditional in SQL, so two concurrent requests cannot
        # both take the final item. A failed rowcount rolls back earlier updates.
        for row in cart_rows:
            result = db.execute(
                update(ProductModel)
                .where(
                    ProductModel.id == row.product_id,
                    ProductModel.status == 1,
                    ProductModel.stock >= row.quantity,
                )
                .values(
                    stock=ProductModel.stock - row.quantity,
                    sales=ProductModel.sales + row.quantity,
                ),
            )
            if result.rowcount != 1:
                raise HTTPException(
                    status_code=422,
                    detail=f"库存不足：{row.product.name}",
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
        db.flush()
        db.execute(
            delete(CartModel).where(
                CartModel.user_id == current_user.id,
            )
        )
        db.commit()
        db.refresh(order)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

    return {
        "code": 0,
        "message": "下单成功",
        "data": order_to_dict(order),
    }


@router.post("/{id}/cancel", response_model=ApiResponse[OrderOut])
def cancel_order(
    id: int = Path(ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cancel a pending order and restore its reserved stock atomically."""

    try:
        order = find_owned_order(db, id, current_user.id)
        try:
            transition_order(order, OrderStatus.CANCELLED)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

        for item in order.items:
            if item.product_id is None:
                raise HTTPException(
                    status_code=422,
                    detail="订单商品已删除，无法恢复库存",
                )
            result = db.execute(
                update(ProductModel)
                .where(ProductModel.id == item.product_id)
                .values(
                    stock=ProductModel.stock + item.quantity,
                    sales=ProductModel.sales - item.quantity,
                ),
            )
            if result.rowcount != 1:
                raise HTTPException(
                    status_code=422,
                    detail="订单商品不存在，无法恢复库存",
                )

        db.commit()
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

    return {
        "code": 0,
        "message": "订单已取消",
        "data": order_to_dict(order),
    }


@router.post("/{id}/pay", response_model=ApiResponse[OrderOut])
def pay_order(
    id: int = Path(ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Simulate payment by moving a pending order to paid and setting paid_at."""

    try:
        order = find_owned_order(db, id, current_user.id)
        try:
            transition_order(order, OrderStatus.PAID)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        order.paid_at = datetime.now(timezone.utc)
        db.commit()
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

    return {
        "code": 0,
        "message": "模拟支付成功",
        "data": order_to_dict(order),
    }
