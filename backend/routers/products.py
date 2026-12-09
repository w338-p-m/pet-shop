from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from database import get_db
from models import Category as CategoryModel
from models import Product as ProductModel
from schemas.common import ApiResponse, ListData
from schemas.product import Category, Product


router = APIRouter(prefix="/api", tags=["商品"])


@router.get(
    "/categories",
    response_model=ApiResponse[ListData[Category]],
)
def list_categories(db: Session = Depends(get_db)):
    """Return all categories in display order."""

    items = db.scalars(
        select(CategoryModel).order_by(CategoryModel.sort),
    ).all()
    return {
        "code": 0,
        "message": "success",
        "data": {
            "items": [
                {
                    "id": item.id,
                    "name": item.name,
                    "sort": item.sort,
                    "icon": item.icon,
                }
                for item in items
            ],
            "total": len(items),
            "page": 1,
            "size": len(items),
        },
    }


@router.get(
    "/products",
    response_model=ApiResponse[ListData[Product]],
)
def list_products(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=50),
    category_id: int | None = Query(default=None, ge=1),
    keyword: str | None = Query(default=None, max_length=50),
    db: Session = Depends(get_db),
):
    """Read active products from SQLite with filter and pagination."""

    conditions = [ProductModel.status == 1]

    if category_id is not None:
        conditions.append(ProductModel.category_id == category_id)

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
        .order_by(ProductModel.id)
        .offset((page - 1) * size)
        .limit(size),
    ).all()

    page_items = [
        {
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
        for product in products
    ]

    return {
        "code": 0,
        "message": "success",
        "data": {
            "items": page_items,
            "total": total,
            "page": page,
            "size": size,
        },
    }


@router.get(
    "/products/{id}",
    response_model=ApiResponse[Product],
)
def get_product(
    id: int = Path(ge=1),
    db: Session = Depends(get_db),
):
    """Read one product from SQLite and keep its active/inactive status."""

    product = db.scalar(
        select(ProductModel)
        .options(joinedload(ProductModel.category))
        .where(ProductModel.id == id),
    )
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在")

    return {
        "code": 0,
        "message": "success",
        "data": {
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
        },
    }
