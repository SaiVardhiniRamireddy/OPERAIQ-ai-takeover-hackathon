"""Business Brain — Reports Routes"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Annotated, List

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user
from app.models.models import AIReport, Sale, Expense, Inventory, Product, User
from app.schemas.schemas import ReportGenerateRequest, ReportOut

router = APIRouter()


async def _generate_report_data(business_id: str, report_type: str, db: AsyncSession) -> dict:
    """Compile financial metrics for the period."""
    days = {"daily": 1, "weekly": 7, "monthly": 30}.get(report_type, 7)
    since = datetime.utcnow() - timedelta(days=days)

    rev_result = await db.execute(
        select(func.sum(Sale.total_amount)).where(Sale.business_id == business_id, Sale.created_at >= since)
    )
    revenue = float(rev_result.scalar() or 0)

    exp_result = await db.execute(
        select(func.sum(Expense.amount)).where(Expense.business_id == business_id, Expense.expense_date >= since)
    )
    expenses = float(exp_result.scalar() or 0)

    order_result = await db.execute(
        select(func.count(Sale.id)).where(Sale.business_id == business_id, Sale.created_at >= since)
    )
    orders = int(order_result.scalar() or 0)

    return {
        "revenue": revenue,
        "expenses": expenses,
        "profit": revenue - expenses,
        "margin_pct": round((revenue - expenses) / revenue * 100, 1) if revenue else 0,
        "order_count": orders,
        "period_days": days,
    }


def _build_markdown_summary(data: dict, report_type: str) -> str:
    period = {"daily": "Today", "weekly": "This Week", "monthly": "This Month"}.get(report_type, "Period")
    return f"""## {period} Executive Summary

| Metric | Value |
|--------|-------|
| 💰 Revenue | ${data['revenue']:,.2f} |
| 💸 Expenses | ${data['expenses']:,.2f} |
| 📈 Gross Profit | ${data['profit']:,.2f} |
| 📊 Margin | {data['margin_pct']}% |
| 🛒 Orders | {data['order_count']} |

### Key Insights
- {"**Strong performance:** Revenue exceeds expenses by " + f"${data['profit']:,.2f}." if data['profit'] > 0 else "**Action required:** Expenses exceed revenue this period."}
- Average order value: ${data['revenue'] / data['order_count']:,.2f if data['order_count'] else 0}

*Report generated automatically by Business Brain AI COO.*
"""


@router.get("/reports", response_model=List[ReportOut])
async def list_reports(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(AIReport)
        .where(AIReport.business_id == current_user.business_id)
        .order_by(AIReport.created_at.desc())
        .limit(50)
    )
    return result.scalars().all()


@router.post("/reports/generate", response_model=ReportOut, status_code=201)
async def generate_report(
    payload: ReportGenerateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    data = await _generate_report_data(current_user.business_id, payload.report_type, db)
    summary = _build_markdown_summary(data, payload.report_type)

    days = {"daily": 1, "weekly": 7, "monthly": 30}.get(payload.report_type, 7)
    report = AIReport(
        business_id=current_user.business_id,
        report_type=payload.report_type,
        title=f"{payload.report_type.capitalize()} Executive Report — {datetime.utcnow().strftime('%Y-%m-%d')}",
        summary=summary,
        data=data,
        period_start=datetime.utcnow() - timedelta(days=days),
        period_end=datetime.utcnow(),
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report
