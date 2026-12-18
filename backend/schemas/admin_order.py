from schemas.order import OrderOut


class AdminOrderOut(OrderOut):
    user_id: int
    username: str
    nickname: str
