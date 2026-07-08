"""
Business Brain — MCP Tool Server
Execution boundary for the AI Orchestrator — all database queries happen here.
8 domain tools with business_id isolation.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import select, func, text
from database import SyncSessionLocal
from app.models.models import (
    Sale, SaleItem, Inventory, Product, Purchase, PurchaseItem,
    Invoice, WhatsAppMessage, Expense, FraudLog, AIReport,
)

TOOL_REGISTRY: dict[str, dict] = {
    "sales_tool": {
        "description": "Aggregates historical revenue, order volumes, and top-selling products.",
        "parameters": {
            "days": {"type": "integer", "description": "Number of past days to analyse (default 30)."},
        },
    },
    "inventory_tool": {
        "description": "Queries current stock levels, calculates sales velocity, and predicts stockout dates.",
        "parameters": {},
    },
    "invoice_tool": {
        "description": "Retrieves parsed invoice data with totals and vendor names.",
        "parameters": {
            "days": {"type": "integer", "description": "Past days to scan (default 30)."},
        },
    },
    "purchase_tool": {
        "description": "Analyses purchase history and identifies top suppliers.",
        "parameters": {
            "days": {"type": "integer", "description": "Past days to analyse (default 30)."},
        },
    },
    "whatsapp_tool": {
        "description": "Searches WhatsApp history for customer intents and sentiment trends.",
        "parameters": {},
    },
    "analytics_tool": {
        "description": "Calculates P&L: revenue, cost, gross profit, and margin delta vs previous period.",
        "parameters": {
            "days": {"type": "integer", "description": "Current period length in days (default 30)."},
        },
    },
    "report_tool": {
        "description": "Generates a structured executive markdown summary report.",
        "parameters": {
            "report_type": {"type": "string", "description": "daily | weekly | monthly"},
        },
    },
    "fraud_tool": {
        "description": "Returns open fraud flags with confidence scores and explanations.",
        "parameters": {},
    },
}


def execute_tool(tool_name: str, args: dict, business_id: str) -> dict[str, Any]:
    """Routes tool call to the appropriate handler and returns JSON-serialisable result."""
    handlers = {
        "sales_tool": _sales_tool,
        "inventory_tool": _inventory_tool,
        "invoice_tool": _invoice_tool,
        "purchase_tool": _purchase_tool,
        "whatsapp_tool": _whatsapp_tool,
        "analytics_tool": _analytics_tool,
        "report_tool": _report_tool,
        "fraud_tool": _fraud_tool,
    }
    handler = handlers.get(tool_name)
    if not handler:
        return {"error": f"Unknown tool: {tool_name}"}
    try:
        return handler(args, business_id)
    except Exception as e:
        return {"error": str(e)}


def _sales_tool(args: dict, business_id: str) -> dict:
    days = int(args.get("days", 30))
    since = datetime.utcnow() - timedelta(days=days)
    db = SyncSessionLocal()
    try:
        rev = db.execute(
            select(func.sum(Sale.total_amount), func.count(Sale.id))
            .where(Sale.business_id == business_id, Sale.created_at >= since)
        ).one()

        top_items = db.execute(
            select(Product.name, func.sum(SaleItem.quantity).label("qty"), func.sum(SaleItem.subtotal).label("rev"))
            .join(SaleItem, SaleItem.product_id == Product.id)
            .join(Sale, Sale.id == SaleItem.sale_id)
            .where(Sale.business_id == business_id, Sale.created_at >= since)
            .group_by(Product.name)
            .order_by(func.sum(SaleItem.subtotal).desc())
            .limit(5)
        ).all()

        return {
            "period_days": days,
            "total_revenue": float(rev[0] or 0),
            "order_count": int(rev[1] or 0),
            "avg_order_value": float((rev[0] or 0) / rev[1]) if rev[1] else 0,
            "top_products": [{"name": r.name, "units_sold": int(r.qty), "revenue": float(r.rev)} for r in top_items],
        }
    finally:
        db.close()


def _inventory_tool(args: dict, business_id: str) -> dict:
    db = SyncSessionLocal()
    try:
        products = db.execute(
            select(Product).where(Product.business_id == business_id, Product.is_active == True)
        ).scalars().all()

        result = []
        for p in products:
            stock = int(db.execute(
                select(func.sum(Inventory.quantity_changed)).where(Inventory.product_id == p.id)
            ).scalar() or 0)

            # Velocity: avg daily sales in last 30 days
            sales_qty = int(db.execute(
                select(func.sum(SaleItem.quantity))
                .join(Sale, Sale.id == SaleItem.sale_id)
                .where(SaleItem.product_id == p.id, Sale.created_at >= datetime.utcnow() - timedelta(days=30))
            ).scalar() or 0)
            velocity = sales_qty / 30
            days_until_stockout = round(stock / velocity) if velocity > 0 else None

            result.append({
                "sku": p.sku,
                "name": p.name,
                "stock": stock,
                "reorder_level": p.reorder_level,
                "daily_velocity": round(velocity, 2),
                "days_until_stockout": days_until_stockout,
                "status": "critical" if stock <= 0 else ("low" if stock <= p.reorder_level else "ok"),
            })

        result.sort(key=lambda x: (x["stock"] <= 0, x["stock"] <= x["reorder_level"]), reverse=True)
        return {"inventory": result, "total_skus": len(result)}
    finally:
        db.close()


def _invoice_tool(args: dict, business_id: str) -> dict:
    days = int(args.get("days", 30))
    since = datetime.utcnow() - timedelta(days=days)
    db = SyncSessionLocal()
    try:
        invoices = db.execute(
            select(Invoice)
            .where(Invoice.business_id == business_id, Invoice.created_at >= since)
            .order_by(Invoice.created_at.desc())
        ).scalars().all()

        total = sum(i.total_amount or 0 for i in invoices)
        flagged = [i for i in invoices if i.is_flagged]

        return {
            "period_days": days,
            "invoice_count": len(invoices),
            "total_spend": total,
            "flagged_count": len(flagged),
            "invoices": [
                {"vendor": i.vendor_name, "amount": i.total_amount, "status": i.ocr_status, "flagged": i.is_flagged}
                for i in invoices[:10]
            ],
        }
    finally:
        db.close()


def _purchase_tool(args: dict, business_id: str) -> dict:
    days = int(args.get("days", 30))
    since = datetime.utcnow() - timedelta(days=days)
    db = SyncSessionLocal()
    try:
        purchases = db.execute(
            select(Purchase)
            .where(Purchase.business_id == business_id, Purchase.created_at >= since)
        ).scalars().all()

        total = sum(p.total_amount for p in purchases)
        return {
            "period_days": days,
            "purchase_count": len(purchases),
            "total_spend": total,
            "purchases": [{"id": p.id, "supplier_id": p.supplier_id, "amount": p.total_amount} for p in purchases[:10]],
        }
    finally:
        db.close()


def _whatsapp_tool(args: dict, business_id: str) -> dict:
    db = SyncSessionLocal()
    try:
        msgs = db.execute(
            select(WhatsAppMessage)
            .where(WhatsAppMessage.business_id == business_id)
            .order_by(WhatsAppMessage.timestamp.desc())
            .limit(50)
        ).scalars().all()

        sentiment_dist = {}
        intent_dist = {}
        for m in msgs:
            sentiment_dist[m.sentiment] = sentiment_dist.get(m.sentiment, 0) + 1
            intent_dist[m.extracted_intent] = intent_dist.get(m.extracted_intent, 0) + 1

        orders = [m for m in msgs if m.extracted_intent == "order"]
        return {
            "total_messages": len(msgs),
            "sentiment_distribution": sentiment_dist,
            "intent_distribution": intent_dist,
            "recent_orders": [{"sender": o.sender, "content": o.content[:200], "items": o.extracted_items} for o in orders[:5]],
        }
    finally:
        db.close()


def _analytics_tool(args: dict, business_id: str) -> dict:
    days = int(args.get("days", 30))
    since = datetime.utcnow() - timedelta(days=days)
    prev_since = since - timedelta(days=days)
    db = SyncSessionLocal()
    try:
        def _period_revenue(start, end):
            r = db.execute(
                select(func.sum(Sale.total_amount))
                .where(Sale.business_id == business_id, Sale.created_at >= start, Sale.created_at < end)
            ).scalar()
            return float(r or 0)

        def _period_expenses(start, end):
            r = db.execute(
                select(func.sum(Expense.amount))
                .where(Expense.business_id == business_id, Expense.expense_date >= start, Expense.expense_date < end)
            ).scalar()
            return float(r or 0)

        current_rev = _period_revenue(since, datetime.utcnow())
        prev_rev = _period_revenue(prev_since, since)
        current_exp = _period_expenses(since, datetime.utcnow())
        prev_exp = _period_expenses(prev_since, since)

        current_profit = current_rev - current_exp
        prev_profit = prev_rev - prev_exp
        rev_delta = ((current_rev - prev_rev) / prev_rev * 100) if prev_rev else 0
        profit_delta = ((current_profit - prev_profit) / abs(prev_profit) * 100) if prev_profit else 0

        return {
            "period_days": days,
            "current_revenue": current_rev,
            "previous_revenue": prev_rev,
            "revenue_delta_pct": round(rev_delta, 1),
            "current_expenses": current_exp,
            "current_profit": current_profit,
            "profit_delta_pct": round(profit_delta, 1),
            "gross_margin_pct": round(current_profit / current_rev * 100, 1) if current_rev else 0,
        }
    finally:
        db.close()


def _report_tool(args: dict, business_id: str) -> dict:
    report_type = args.get("report_type", "weekly")
    analytics = _analytics_tool({"days": {"daily": 1, "weekly": 7, "monthly": 30}.get(report_type, 7)}, business_id)
    return {
        "report_type": report_type,
        "summary": f"Revenue ${analytics['current_revenue']:,.2f} | Profit ${analytics['current_profit']:,.2f} | Margin {analytics['gross_margin_pct']}%",
        "data": analytics,
    }


def _fraud_tool(args: dict, business_id: str) -> dict:
    db = SyncSessionLocal()
    try:
        logs = db.execute(
            select(FraudLog)
            .where(FraudLog.business_id == business_id, FraudLog.status == "open")
            .order_by(FraudLog.confidence_score.desc())
            .limit(20)
        ).scalars().all()

        return {
            "open_flags": len(logs),
            "flags": [
                {
                    "id": f.id,
                    "type": f.flag_type,
                    "confidence": f.confidence_score,
                    "explanation": f.explanation,
                }
                for f in logs
            ],
        }
    finally:
        db.close()


def get_tool_definitions() -> list[dict]:
    """Returns tool definitions in a format compatible with Gemini/OpenAI function calling."""
    return [
        {
            "name": name,
            "description": meta["description"],
            "parameters": {
                "type": "object",
                "properties": meta.get("parameters", {}),
            },
        }
        for name, meta in TOOL_REGISTRY.items()
    ]
