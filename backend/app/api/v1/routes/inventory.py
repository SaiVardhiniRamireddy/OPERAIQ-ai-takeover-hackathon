"""Business Brain — Inventory Routes"""
from __future__ import annotations

from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user, require_staff
from app.models.models import Inventory, Product, User
from app.schemas.schemas import InventoryAdjust, InventoryOut

router = APIRouter()


@router.get("/inventory", response_model=List[dict])
async def get_stock_levels(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Returns aggregated current stock level per product."""
    products_q = await db.execute(
        select(Product).where(
            Product.business_id == current_user.business_id,
            Product.is_active == True
        )
    )
    products = products_q.scalars().all()

    result = []
    for p in products:
        stock_q = await db.execute(
            select(func.sum(Inventory.quantity_changed)).where(Inventory.product_id == p.id)
        )
        stock = int(stock_q.scalar() or 0)
        result.append({
            "product_id": p.id,
            "sku": p.sku,
            "name": p.name,
            "category": p.category,
            "quantity_on_hand": stock,
            "reorder_level": p.reorder_level,
            "is_low": stock <= p.reorder_level,
            "cost_price": p.cost_price,
            "selling_price": p.selling_price,
        })
    return result


@router.get("/inventory/{product_id}/history", response_model=List[InventoryOut])
async def get_inventory_history(
    product_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(50, ge=1, le=200),
):
    # Verify product belongs to business
    p_result = await db.execute(
        select(Product).where(Product.id == product_id, Product.business_id == current_user.business_id)
    )
    if not p_result.scalar_one_or_none():
        raise HTTPException(404, "Product not found.")

    result = await db.execute(
        select(Inventory)
        .where(Inventory.product_id == product_id)
        .order_by(Inventory.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()


@router.post("/inventory/adjust", response_model=InventoryOut, status_code=201)
async def adjust_inventory(
    payload: InventoryAdjust,
    current_user: Annotated[User, Depends(require_staff)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    # Verify product
    p_result = await db.execute(
        select(Product).where(Product.id == payload.product_id, Product.business_id == current_user.business_id)
    )
    product = p_result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found.")

    # Compute new quantity
    stock_q = await db.execute(
        select(func.sum(Inventory.quantity_changed)).where(Inventory.product_id == payload.product_id)
    )
    current_stock = int(stock_q.scalar() or 0)
    new_stock = current_stock + payload.quantity_changed

    record = Inventory(
        product_id=payload.product_id,
        quantity_on_hand=new_stock,
        movement_type=payload.movement_type,
        quantity_changed=payload.quantity_changed,
        reason=payload.reason,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record
