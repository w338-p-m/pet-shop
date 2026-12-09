from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from database import get_db
from dependencies import require_admin
from models import Category as CategoryModel
from models import Product as ProductModel
from schemas.admin_product import (
    AdminProductCreate,
    AdminProductUpdate,
    ProductStatusUpdate,
)
from schemas.common import ApiResponse, ListData
from schemas.product import Product


router = APIRouter(
    prefix="/api/admin/products",
    tags=["后台商品模板"],
)


def serialize_product(product: ProductModel) -> dict:
    """Convert a database product into the shared response shape."""

    return {
        "id": product.id,
        "category_id": product.category_id,
        "category_name": product.category.name,
        "name": product.name,
        "subtitle": product.subtitle,
        "price": product.price,
        "stock": product.stock,
        "sales": product.sales,
        "main_image": product.main_image,
        "description": product.description,
        "status": product.status,
        "created_at": product.created_at,
    }


@router.get("", response_model=ApiResponse[ListData[Product]])
def list_admin_products(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    status: int | None = Query(default=None, ge=0, le=1),
    keyword: str | None = Query(default=None, max_length=50),
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Return all products, including inactive ones, for the admin table."""

    conditions = []
    if status is not None:
        conditions.append(ProductModel.status == status)

    if keyword:
        pattern = f"%{keyword.strip()}%"
        conditions.append(
            or_(
                ProductModel.name.ilike(pattern),
                ProductModel.subtitle.ilike(pattern),
            )
        )

    total = db.scalar(
        select(func.count(ProductModel.id)).where(*conditions),
    ) or 0
    products = db.scalars(
        select(ProductModel)
        .options(joinedload(ProductModel.category))
        .where(*conditions)
        .order_by(ProductModel.id.desc())
        .offset((page - 1) * size)
        .limit(size),
    ).all()

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "items": [serialize_product(product) for product in products],
            "total": total,
            "page": page,
            "size": size,
        },
    }


@router.post("", response_model=ApiResponse[Product])
def create_admin_product(
    payload: AdminProductCreate,
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Create one product for the admin form."""

    category = db.get(CategoryModel, payload.category_id)
    if category is None:
        raise HTTPException(status_code=422, detail="商品分类不存在")

    product = ProductModel(
        category_id=payload.category_id,
        name=payload.name.strip(),
        subtitle=payload.subtitle,
        price=payload.price,
        stock=payload.stock,
        sales=0,
        main_image=payload.main_image,
        description=payload.description,
        status=payload.status,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    product.category = category

    return {
        "code": 0,
        "message": "新增成功",
        "data": serialize_product(product),
    }


@router.put("/{id}", response_model=ApiResponse[Product])
def update_admin_product(
    payload: AdminProductUpdate,
    id: int,
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Edit all editable product fields from the admin dialog."""

    product = db.get(ProductModel, id)
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在")

    category = db.get(CategoryModel, payload.category_id)
    if category is None:
        raise HTTPException(status_code=422, detail="商品分类不存在")

    product.category_id = payload.category_id
    product.name = payload.name.strip()
    product.subtitle = payload.subtitle
    product.price = payload.price
    product.stock = payload.stock
    product.main_image = payload.main_image
    product.description = payload.description
    product.status = payload.status
    product.category = category
    db.commit()
    db.refresh(product)

    return {
        "code": 0,
        "message": "修改成功",
        "data": serialize_product(product),
    }


@router.patch("/{id}/status", response_model=ApiResponse[Product])
def switch_admin_product_status(
    payload: ProductStatusUpdate,
    id: int,
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Switch a product between active and inactive."""

    product = db.scalar(
        select(ProductModel)
        .options(joinedload(ProductModel.category))
        .where(ProductModel.id == id),
    )
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在")

    product.status = payload.status
    db.commit()
    db.refresh(product)

    return {
        "code": 0,
        "message": "已上架" if payload.status == 1 else "已下架",
        "data": serialize_product(product),
    }


@router.delete("/{id}", response_model=ApiResponse[None])
def delete_admin_product(
    id: int,
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Delete one product."""

    product = db.get(ProductModel, id)
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在")

    db.delete(product)
    db.commit()
    return {
        "code": 0,
        "message": "已删除",
        "data": None,
    }
