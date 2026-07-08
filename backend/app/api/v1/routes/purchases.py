"""Business Brain — Purchases & Purchase Orders Routes"""
from __future__ import annotations

from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user, require_manager
from app.models.models import Purchase, PurchaseItem, PurchaseOrder, PurchaseOrderItem, Inventory, User
from app.schemas.schemas import PurchaseCreate, PurchaseOut, PurchaseOrderCreate, PurchaseOrderOut

router = APIRouter()


@router.get("/purchases", response_model=List[PurchaseOut])
async def list_purchases(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    result = await db.execute(
        select(Purchase)
        .where(Purchase.business_id == current_user.business_id)
        .order_by(Purchase.created_at.desc())
        .offset((page - 1) * page_size).limit(page_size)
    )
    return result.scalars().all()


@router.post("/purchases", response_model=PurchaseOut, status_code=201)
async def create_purchase(
    payload: PurchaseCreate,
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    total = sum(i.quantity * i.unit_cost for i in payload.items)
    purchase = Purchase(
        business_id=current_user.business_id,
        supplier_id=payload.supplier_id,
        reference_number=payload.reference_number,
        total_amount=total,
        notes=payload.notes,
    )
    db.add(purchase)
    await db.flush()

    for item_data in payload.items:
        item = PurchaseItem(
            purchase_id=purchase.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            unit_cost=item_data.unit_cost,
            subtotal=item_data.quantity * item_data.unit_cost,
        )
        db.add(item)

        # Record inventory increase
        stock_q = await db.execute(
            select(func.sum(Inventory.quantity_changed)).where(Inventory.product_id == item_data.product_id)
        )
        current_stock = int(stock_q.scalar() or 0)
        inv = Inventory(
            product_id=item_data.product_id,
            quantity_on_hand=current_stock + item_data.quantity,
            movement_type="purchase",
            quantity_changed=item_data.quantity,
            reason=f"Purchase {purchase.id}",
            reference_id=purchase.id,
        )
        db.add(inv)

    await db.commit()
    await db.refresh(purchase)
    return purchase


# ── Purchase Orders ───────────────────────────────────────────────────────────
@router.get("/purchase-orders", response_model=List[PurchaseOrderOut])
async def list_purchase_orders(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(PurchaseOrder)
        .where(PurchaseOrder.business_id == current_user.business_id)
        .order_by(PurchaseOrder.created_at.desc())
    )
    return result.scalars().all()


@router.post("/purchase-orders", response_model=PurchaseOrderOut, status_code=201)
async def create_purchase_order(
    payload: PurchaseOrderCreate,
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    total = sum(i.quantity_ordered * i.estimated_cost for i in payload.items)
    po = PurchaseOrder(
        business_id=current_user.business_id,
        supplier_id=payload.supplier_id,
        total_estimated=total,
        notes=payload.notes,
        expected_delivery=payload.expected_delivery,
    )
    db.add(po)
    await db.flush()

    for item_data in payload.items:
        poi = PurchaseOrderItem(
            order_id=po.id,
            product_id=item_data.product_id,
            quantity_ordered=item_data.quantity_ordered,
            estimated_cost=item_data.estimated_cost,
        )
        db.add(poi)

    await db.commit()
    await db.refresh(po)
    return po


@router.patch("/purchase-orders/{po_id}/status", response_model=PurchaseOrderOut)
async def update_po_status(
    po_id: str,
    status: str,
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(PurchaseOrder).where(PurchaseOrder.id == po_id, PurchaseOrder.business_id == current_user.business_id)
    )
    po = result.scalar_one_or_none()
    if not po:
        raise HTTPException(404, "Purchase order not found.")
    po.status = status
    await db.commit()
    await db.refresh(po)
    return po
