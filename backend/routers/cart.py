from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database import get_db
from dependencies import get_current_user
from models import Cart as CartModel
from models import Product as ProductModel
from models import User
from schemas.cart import AddCartRequest, CartListData, UpdateCartRequest
from schemas.common import ApiResponse


router = APIRouter(prefix="/api/cart", tags=["购物车"])


def find_active_product(
    db: Session,
    product_id: int,
) -> ProductModel | None:
    """Return a product only when it exists and is currently active."""

    return db.scalar(
        select(ProductModel).where(
            ProductModel.id == product_id,
            ProductModel.status == 1,
        ),
    )


def cart_response(db: Session, user_id: int) -> dict:
    """Read the user's cart and calculate quantities and amounts."""

    rows = db.scalars(
        select(CartModel)
        .options(joinedload(CartModel.product))
        .where(CartModel.user_id == user_id)
        .order_by(CartModel.id),
    ).all()

    items = []
    total_quantity = 0
    total_amount = 0

    for row in rows:
        subtotal = row.product.price * row.quantity
        total_quantity += row.quantity
        total_amount += subtotal
        items.append(
            {
                "id": row.id,
                "product_id": row.product_id,
                "product_name": row.product.name,
                "product_image": row.product.main_image,
                "price": row.product.price,
                "quantity": row.quantity,
                "subtotal": subtotal,
                "stock": row.product.stock,
            }
        )

    return {
        "code": 0,
        "message": "success",
        "data": {
            "items": items,
            "total": len(items),
            "page": 1,
            "size": len(items),
            "total_quantity": total_quantity,
            "total_amount": total_amount,
        },
    }


@router.get("", response_model=ApiResponse[CartListData])
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return the current user's persisted cart."""

    return cart_response(db, current_user.id)


@router.post("", response_model=ApiResponse[CartListData])
def add_to_cart(
    payload: AddCartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add a product or increase its quantity in the current cart."""

    product = find_active_product(db, payload.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在或已下架")

    existing = db.scalar(
        select(CartModel).where(
            CartModel.user_id == current_user.id,
            CartModel.product_id == payload.product_id,
        ),
    )
    new_quantity = payload.quantity + (
        existing.quantity if existing else 0
    )
    if new_quantity > product.stock:
        raise HTTPException(
            status_code=422,
            detail=f"库存不足，当前库存为 {product.stock}",
        )

    if existing:
        existing.quantity = new_quantity
    else:
        db.add(
            CartModel(
                user_id=current_user.id,
                product_id=payload.product_id,
                quantity=payload.quantity,
            )
        )

    db.commit()
    return cart_response(db, current_user.id)


@router.patch("/{id}", response_model=ApiResponse[CartListData])
def update_cart_item(
    payload: UpdateCartRequest,
    id: int = Path(ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Change the quantity of one cart item owned by the current user."""

    item = db.scalar(
        select(CartModel)
        .options(joinedload(CartModel.product))
        .where(
            CartModel.id == id,
            CartModel.user_id == current_user.id,
        ),
    )
    if item is None:
        raise HTTPException(status_code=404, detail="购物车商品不存在")

    if item.product.status != 1:
        raise HTTPException(status_code=422, detail="商品已下架")

    if payload.quantity > item.product.stock:
        raise HTTPException(
            status_code=422,
            detail=f"库存不足，当前库存为 {item.product.stock}",
        )

    item.quantity = payload.quantity
    db.commit()
    return cart_response(db, current_user.id)


@router.delete("/{id}", response_model=ApiResponse[CartListData])
def delete_cart_item(
    id: int = Path(ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete one cart item owned by the current user."""

    item = db.scalar(
        select(CartModel).where(
            CartModel.id == id,
            CartModel.user_id == current_user.id,
        ),
    )
    if item is None:
        raise HTTPException(status_code=404, detail="购物车商品不存在")

    db.delete(item)
    db.commit()
    return cart_response(db, current_user.id)
