"""Business Brain — Sales Routes"""
from __future__ import annotations

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user, require_manager
from app.models.models import Sale, SaleItem, Inventory, Product, User
from app.schemas.schemas import SaleCreate, SaleOut

router = APIRouter()


from sqlalchemy.orm import selectinload

@router.get("/sales", response_model=List[SaleOut])
async def list_sales(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    result = await db.execute(
        select(Sale)
        .options(selectinload(Sale.items))
        .where(Sale.business_id == current_user.business_id)
        .order_by(Sale.created_at.desc())
        .offset((page - 1) * page_size).limit(page_size)
    )
    return result.scalars().all()


@router.post("/sales", response_model=SaleOut, status_code=201)
async def create_sale(
    payload: SaleCreate,
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    # Compute total
    total = sum(i.quantity * i.unit_price for i in payload.items)
    total = total - payload.discount + payload.tax

    sale = Sale(
        business_id=current_user.business_id,
        customer_id=payload.customer_id,
        invoice_number=payload.invoice_number,
        total_amount=total,
        discount=payload.discount,
        tax=payload.tax,
        payment_method=payload.payment_method,
        notes=payload.notes,
    )
    db.add(sale)
    await db.flush()

    for item_data in payload.items:
        item = SaleItem(
            sale_id=sale.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            unit_price=item_data.unit_price,
            subtotal=item_data.quantity * item_data.unit_price,
        )
        db.add(item)

        # Record inventory movement (negative for sales)
        stock_q = await db.execute(
            select(func.sum(Inventory.quantity_changed)).where(Inventory.product_id == item_data.product_id)
        )
        current_stock = int(stock_q.scalar() or 0)
        inv = Inventory(
            product_id=item_data.product_id,
            quantity_on_hand=current_stock - item_data.quantity,
            movement_type="sale",
            quantity_changed=-item_data.quantity,
            reason=f"Sale {sale.id}",
            reference_id=sale.id,
        )
        db.add(inv)

    await db.commit()
    await db.refresh(sale)
    return sale


@router.get("/sales/{sale_id}", response_model=SaleOut)
async def get_sale(
    sale_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Sale)
        .options(selectinload(Sale.items))
        .where(Sale.id == sale_id, Sale.business_id == current_user.business_id)
    )
    sale = result.scalar_one_or_none()
    if not sale:
        raise HTTPException(404, "Sale not found.")
    return sale


@router.get("/sales/analytics/summary")
async def sales_summary(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Returns total revenue, order count, and average order value."""
    result = await db.execute(
        select(
            func.count(Sale.id).label("order_count"),
            func.sum(Sale.total_amount).label("total_revenue"),
            func.avg(Sale.total_amount).label("avg_order_value"),
        ).where(Sale.business_id == current_user.business_id)
    )
    row = result.one()
    return {
        "order_count": row.order_count or 0,
        "total_revenue": float(row.total_revenue or 0),
        "avg_order_value": float(row.avg_order_value or 0),
    }
