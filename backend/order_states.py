from enum import IntEnum

from models import Order


class OrderStatus(IntEnum):
    PENDING = 0
    PAID = 1
    SHIPPED = 2
    COMPLETED = 3
    CANCELLED = 4


ALLOWED_TRANSITIONS = {
    OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
    OrderStatus.PAID: {OrderStatus.SHIPPED},
    OrderStatus.SHIPPED: {OrderStatus.COMPLETED},
    OrderStatus.COMPLETED: set(),
    OrderStatus.CANCELLED: set(),
}


def transition_order(order: Order, target: OrderStatus) -> None:
    """Apply one legal state transition or raise a business-rule error."""

    try:
        current = OrderStatus(order.status)
    except ValueError as exc:
        raise ValueError("订单状态数据异常") from exc

    if target not in ALLOWED_TRANSITIONS[current]:
        raise ValueError("当前订单状态不允许执行此操作")
    order.status = int(target)
