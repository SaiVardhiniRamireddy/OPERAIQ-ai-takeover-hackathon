"""Business Brain — Alerts Routes"""
from __future__ import annotations

from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user
from app.models.models import Alert, User
from app.schemas.schemas import AlertOut

router = APIRouter()


@router.get("/alerts", response_model=List[AlertOut])
async def list_alerts(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    unread_only: bool = False,
):
    q = select(Alert).where(Alert.business_id == current_user.business_id)
    if unread_only:
        q = q.where(Alert.is_read == False)
    q = q.order_by(Alert.created_at.desc()).limit(100)
    result = await db.execute(q)
    return result.scalars().all()


@router.patch("/alerts/{alert_id}/read", response_model=AlertOut)
async def mark_read(
    alert_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.business_id == current_user.business_id)
    )
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(404, "Alert not found.")
    alert.is_read = True
    await db.commit()
    await db.refresh(alert)
    return alert


@router.patch("/alerts/read-all", status_code=204)
async def mark_all_read(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Alert).where(Alert.business_id == current_user.business_id, Alert.is_read == False)
    )
    for alert in result.scalars().all():
        alert.is_read = True
    await db.commit()
