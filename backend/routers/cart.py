from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models import Product as ProductModel
from schemas.cart import AddCartRequest, CartListData, UpdateCartRequest
from schemas.common import ApiResponse


router = APIRouter(prefix="/api/cart", tags=["购物车"])


# The first version stores the demo cart in memory so the frontend can connect.
CART_ITEMS = {
    1: [
        {
            "id": 1,
            "product_id": 1,
            "product_name": "猫咪成猫粮",
            "product_image": "/static/products/product-placeholder.svg",
            "price": 12900,
            "quantity": 2,
            "stock": 20,
        }
    ]
}
NEXT_CART_ID = 2


def find_product(db: Session, product_id: int) -> ProductModel | None:
    """Find a product that is available for purchase."""

    return db.scalar(
        select(ProductModel).where(
            ProductModel.id == product_id,
            ProductModel.status == 1,
        ),
    )


def cart_response(user_id: int) -> dict:
    """Build cart data using the frontend's list and amount conventions."""

    user_cart = CART_ITEMS.setdefault(user_id, [])
    items = []
    total_quantity = 0
    total_amount = 0

    for item in user_cart:
        subtotal = item["price"] * item["quantity"]
        total_quantity += item["quantity"]
        total_amount += subtotal
        items.append({**item, "subtotal": subtotal})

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
def get_cart(current_user = Depends(get_current_user)):
    """Return the current user's cart."""

    return cart_response(current_user.id)


@router.post("", response_model=ApiResponse[CartListData])
def add_to_cart(
    payload: AddCartRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add a product or increase its quantity in the current cart."""

    global NEXT_CART_ID

    product = find_product(db, payload.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在或已下架")

    user_cart = CART_ITEMS.setdefault(current_user.id, [])
    existing_item = next(
        (item for item in user_cart if item["product_id"] == payload.product_id),
        None,
    )
    new_quantity = payload.quantity + (
        existing_item["quantity"] if existing_item else 0
    )
    if new_quantity > product.stock:
        raise HTTPException(
            status_code=422,
            detail=f"库存不足，当前库存为 {product.stock}",
        )

    if existing_item:
        existing_item["quantity"] = new_quantity
        existing_item["stock"] = product.stock
    else:
        user_cart.append(
            {
                "id": NEXT_CART_ID,
                "product_id": product.id,
                "product_name": product.name,
                "product_image": product.main_image,
                "price": product.price,
                "quantity": payload.quantity,
                "stock": product.stock,
            }
        )
        NEXT_CART_ID += 1

    return cart_response(current_user.id)


@router.patch(
    "/{id}",
    response_model=ApiResponse[CartListData],
)
def update_cart_item(
    payload: UpdateCartRequest,
    id: int = Path(ge=1),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Change the quantity of one cart item."""

    item = next(
        (
            cart_item
            for cart_item in CART_ITEMS.setdefault(current_user.id, [])
            if cart_item["id"] == id
        ),
        None,
    )
    if item is None:
        raise HTTPException(status_code=404, detail="购物车商品不存在")

    product = find_product(db, item["product_id"])
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在或已下架")

    if payload.quantity > product.stock:
        raise HTTPException(
            status_code=422,
            detail=f"库存不足，当前库存为 {product.stock}",
        )

    item["quantity"] = payload.quantity
    item["stock"] = product.stock
    return cart_response(current_user.id)


@router.delete(
    "/{id}",
    response_model=ApiResponse[CartListData],
)
def delete_cart_item(
    id: int = Path(ge=1),
    current_user = Depends(get_current_user),
):
    """Delete one item from the current cart."""

    user_cart = CART_ITEMS.setdefault(current_user.id, [])
    item = next(
        (cart_item for cart_item in user_cart if cart_item["id"] == id),
        None,
    )
    if item is None:
        raise HTTPException(status_code=404, detail="购物车商品不存在")

    user_cart.remove(item)
    return cart_response(current_user.id)
