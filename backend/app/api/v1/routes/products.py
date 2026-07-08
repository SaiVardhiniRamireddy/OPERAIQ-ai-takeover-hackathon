"""Business Brain — Products Routes"""
from __future__ import annotations

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user, require_manager
from app.models.models import Product, Inventory, User
from app.schemas.schemas import ProductCreate, ProductUpdate, ProductOut

router = APIRouter()


async def _current_stock(db: AsyncSession, product_id: str) -> int:
    result = await db.execute(
        select(func.sum(Inventory.quantity_changed))
        .where(Inventory.product_id == product_id)
    )
    return int(result.scalar() or 0)


@router.get("/products", response_model=List[ProductOut])
async def list_products(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    q = select(Product).where(Product.business_id == current_user.business_id, Product.is_active == True)
    if category:
        q = q.where(Product.category == category)
    if search:
        q = q.where(Product.name.ilike(f"%{search}%"))
    q = q.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    products = result.scalars().all()

    out = []
    for p in products:
        stock = await _current_stock(db, p.id)
        d = ProductOut.model_validate(p)
        d.current_stock = stock
        out.append(d)
    return out


@router.post("/products", response_model=ProductOut, status_code=201)
async def create_product(
    payload: ProductCreate,
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    product = Product(**payload.model_dump(), business_id=current_user.business_id)
    db.add(product)
    await db.commit()
    await db.refresh(product)
    d = ProductOut.model_validate(product)
    d.current_stock = 0
    return d


@router.get("/products/{product_id}", response_model=ProductOut)
async def get_product(
    product_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.business_id == current_user.business_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found.")
    d = ProductOut.model_validate(product)
    d.current_stock = await _current_stock(db, product_id)
    return d


@router.patch("/products/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: str,
    payload: ProductUpdate,
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.business_id == current_user.business_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found.")
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(product, k, v)
    await db.commit()
    await db.refresh(product)
    d = ProductOut.model_validate(product)
    d.current_stock = await _current_stock(db, product_id)
    return d


@router.delete("/products/{product_id}", status_code=204)
async def delete_product(
    product_id: str,
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.business_id == current_user.business_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found.")
    product.is_active = False
    await db.commit()
