from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from database import get_db
from dependencies import require_admin
from models import Order as OrderModel
from order_states import OrderStatus, transition_order
from routers.orders import order_to_dict
from schemas.admin_order import AdminOrderOut
from schemas.common import ApiResponse, ListData


router = APIRouter(prefix="/api/admin/orders", tags=["后台-订单"])


def serialize_admin_order(order: OrderModel) -> dict:
    """Add customer identity fields needed by the admin order table."""

    data = order_to_dict(order)
    data.update(
        {
            "user_id": order.user_id,
            "username": order.user.username,
            "nickname": order.user.nickname,
        }
    )
    return data


@router.get("", response_model=ApiResponse[ListData[AdminOrderOut]])
def list_admin_orders(
    status: int | None = Query(default=None, ge=0, le=4),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Return all customer orders with newest orders first."""

    conditions = []
    if status is not None:
        conditions.append(OrderModel.status == status)

    total = db.scalar(
        select(func.count(OrderModel.id)).where(*conditions),
    ) or 0
    orders = db.scalars(
        select(OrderModel)
        .options(
            joinedload(OrderModel.user),
            selectinload(OrderModel.items),
        )
        .where(*conditions)
        .order_by(OrderModel.id.desc())
        .offset((page - 1) * size)
        .limit(size),
    ).all()

    return {
        "code": 0,
        "message": "success",
        "data": {
            "items": [serialize_admin_order(order) for order in orders],
            "total": total,
            "page": page,
            "size": size,
        },
    }


@router.post("/{id}/ship", response_model=ApiResponse[AdminOrderOut])
def ship_order(
    id: int = Path(ge=1),
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Move one paid order to shipped; repeated or illegal moves return 422."""

    order = db.scalar(
        select(OrderModel)
        .options(
            joinedload(OrderModel.user),
            selectinload(OrderModel.items),
        )
        .where(OrderModel.id == id),
    )
    if order is None:
        raise HTTPException(status_code=404, detail="订单不存在")

    try:
        transition_order(order, OrderStatus.SHIPPED)
    except ValueError as error:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(error)) from error

    db.commit()
    return {
        "code": 0,
        "message": "发货成功",
        "data": serialize_admin_order(order),
    }
