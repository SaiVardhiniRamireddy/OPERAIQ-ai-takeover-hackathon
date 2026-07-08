"""Business Brain — Fraud Logs Routes"""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user, require_admin
from app.models.models import FraudLog, User
from app.schemas.schemas import FraudLogOut, FraudResolveRequest

router = APIRouter()


@router.get("/fraud", response_model=List[FraudLogOut])
async def list_fraud_logs(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    status: str = "open",
):
    q = select(FraudLog).where(FraudLog.business_id == current_user.business_id)
    if status != "all":
        q = q.where(FraudLog.status == status)
    q = q.order_by(FraudLog.created_at.desc()).limit(100)
    result = await db.execute(q)
    return result.scalars().all()


@router.patch("/fraud/{fraud_id}/resolve", response_model=FraudLogOut)
async def resolve_fraud(
    fraud_id: str,
    payload: FraudResolveRequest,
    current_user: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(FraudLog).where(FraudLog.id == fraud_id, FraudLog.business_id == current_user.business_id)
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(404, "Fraud log not found.")
    if payload.status not in ("resolved", "false_positive"):
        raise HTTPException(400, "Status must be 'resolved' or 'false_positive'.")
    log.status = payload.status
    log.resolved_by = current_user.id
    log.resolved_at = datetime.utcnow()
    await db.commit()
    await db.refresh(log)
    return log
