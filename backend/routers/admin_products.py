"""后台商品接口（C 的第一个真实后端交付物）。

四个接口：
    GET    /api/admin/products              列表（分页 + 关键词）
    POST   /api/admin/products              新增
    PUT    /api/admin/products/{id}          编辑
    PATCH  /api/admin/products/{id}/status   上架/下架
    DELETE /api/admin/products/{id}          删除

全部要求 admin 角色：无 token → 401，普通用户 → 403。
金额单位「分」，字段 snake_case。
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db import Product, get_db
from schemas import ProductIn, StatusIn, ok
from security import require_admin

router = APIRouter(prefix="/api/admin/products", tags=["后台-商品"])


def _to_dict(p: Product) -> dict:
    return {
        "id": p.id,
        "category_id": p.category_id,
        "name": p.name,
        "subtitle": p.subtitle,
        "price": p.price,
        "stock": p.stock,
        "sales": p.sales,
        "main_image": p.main_image,
        "description": p.description,
        "status": p.status,
        "created_at": p.created_at,
    }


@router.get("")
def list_products(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    keyword: str | None = None,
    status: int | None = None,
    db: Session = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    stmt = select(Product)
    if keyword:
        stmt = stmt.where(Product.name.like(f"%{keyword}%"))
    if status is not None:
        stmt = stmt.where(Product.status == status)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(
        stmt.order_by(Product.id.desc()).offset((page - 1) * size).limit(size)
    ).all()

    return ok(
        {
            "items": [_to_dict(p) for p in rows],
            "total": total,
            "page": page,
            "size": size,
        }
    )


@router.post("")
def create_product(
    body: ProductIn,
    db: Session = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    product = Product(**body.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return ok(_to_dict(product), "新增成功")


@router.put("/{product_id}")
def update_product(
    product_id: int,
    body: ProductIn,
    db: Session = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "商品不存在")
    for key, value in body.model_dump().items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return ok(_to_dict(product), "修改成功")


@router.patch("/{product_id}/status")
def switch_status(
    product_id: int,
    body: StatusIn,
    db: Session = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "商品不存在")
    product.status = body.status
    db.commit()
    db.refresh(product)
    return ok(_to_dict(product), "已上架" if body.status == 1 else "已下架")


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "商品不存在")
    db.delete(product)
    db.commit()
    return ok(None, "已删除")
