"""Business Brain — WhatsApp Message Import & Analytics Routes"""
from __future__ import annotations

import re
from datetime import datetime
from typing import Annotated, List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user, require_manager
from app.models.models import WhatsAppMessage, User
from app.schemas.schemas import WhatsAppMessageOut

router = APIRouter()

# WhatsApp export line pattern: [DD/MM/YYYY, HH:MM:SS] Sender: Message
WA_PATTERN = re.compile(
    r"\[?(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}),\s*(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?)\]?\s*-?\s*([^:]+):\s*(.*)"
)

ORDER_KEYWORDS = ["order", "want", "need", "buy", "purchase", "book", "reserve"]
COMPLAINT_KEYWORDS = ["problem", "issue", "wrong", "broken", "refund", "cancel", "complaint"]


def _analyse_message(content: str):
    """Simple rule-based sentiment + intent classification."""
    content_lower = content.lower()

    # Sentiment via TextBlob if available, else heuristic
    try:
        from textblob import TextBlob
        polarity = TextBlob(content).sentiment.polarity
        if polarity > 0.1:
            sentiment, score = "positive", polarity
        elif polarity < -0.1:
            sentiment, score = "negative", polarity
        else:
            sentiment, score = "neutral", polarity
    except Exception:
        if any(w in content_lower for w in ["great", "good", "thanks", "happy"]):
            sentiment, score = "positive", 0.5
        elif any(w in content_lower for w in ["bad", "wrong", "issue", "problem"]):
            sentiment, score = "negative", -0.5
        else:
            sentiment, score = "neutral", 0.0

    # Intent
    if any(w in content_lower for w in COMPLAINT_KEYWORDS):
        intent = "complaint"
    elif any(w in content_lower for w in ORDER_KEYWORDS):
        intent = "order"
    else:
        intent = "inquiry"

    # Extract quantity mentions (e.g., "5 units", "3 boxes")
    items = {}
    qty_matches = re.findall(r"(\d+)\s+(unit|box|kg|litre|liter|piece|pc|pack)s?", content_lower)
    for qty, unit in qty_matches:
        items[unit] = items.get(unit, 0) + int(qty)

    return sentiment, score, intent, items if items else None


def _parse_wa_line(line: str):
    match = WA_PATTERN.match(line.strip())
    if not match:
        return None
    date_str, time_str, sender, content = match.groups()

    # Normalize date
    date_str = date_str.replace("-", "/")
    parts = date_str.split("/")
    if len(parts[2]) == 2:
        parts[2] = "20" + parts[2]
    try:
        ts = datetime.strptime(f"{'/'.join(parts)} {time_str.strip()}", "%d/%m/%Y %H:%M:%S")
    except ValueError:
        try:
            ts = datetime.strptime(f"{'/'.join(parts)} {time_str.strip()}", "%d/%m/%Y %H:%M")
        except ValueError:
            ts = datetime.utcnow()

    return sender.strip(), content.strip(), ts


@router.post("/whatsapp/import", status_code=201)
async def import_whatsapp(
    current_user: Annotated[User, Depends(require_manager)],
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
):
    """Accepts a WhatsApp .txt export and parses it into structured messages."""
    if not file.filename.endswith(".txt"):
        raise HTTPException(400, "Only .txt WhatsApp export files are supported.")

    content = (await file.read()).decode("utf-8", errors="replace")
    lines = content.splitlines()

    imported = 0
    # Merge multi-line messages
    merged_lines = []
    current = ""
    for line in lines:
        if WA_PATTERN.match(line.strip()):
            if current:
                merged_lines.append(current)
            current = line
        else:
            current += " " + line
    if current:
        merged_lines.append(current)

    for line in merged_lines:
        parsed = _parse_wa_line(line)
        if not parsed:
            continue
        sender, msg_content, ts = parsed
        sentiment, score, intent, items = _analyse_message(msg_content)

        msg = WhatsAppMessage(
            business_id=current_user.business_id,
            sender=sender,
            content=msg_content,
            timestamp=ts,
            sentiment=sentiment,
            sentiment_score=score,
            extracted_intent=intent,
            extracted_items=items,
        )
        db.add(msg)
        imported += 1

    await db.commit()
    return {"imported": imported, "message": f"Parsed {imported} WhatsApp messages."}


@router.get("/whatsapp/messages", response_model=List[WhatsAppMessageOut])
async def list_messages(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(WhatsAppMessage)
        .where(WhatsAppMessage.business_id == current_user.business_id)
        .order_by(WhatsAppMessage.timestamp.desc())
        .limit(200)
    )
    return result.scalars().all()


@router.get("/whatsapp/analytics")
async def whatsapp_analytics(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Returns sentiment distribution and intent breakdown."""
    result = await db.execute(
        select(
            WhatsAppMessage.sentiment,
            func.count(WhatsAppMessage.id).label("count")
        )
        .where(WhatsAppMessage.business_id == current_user.business_id)
        .group_by(WhatsAppMessage.sentiment)
    )
    sentiment_dist = {row.sentiment: row.count for row in result}

    intent_result = await db.execute(
        select(
            WhatsAppMessage.extracted_intent,
            func.count(WhatsAppMessage.id).label("count")
        )
        .where(WhatsAppMessage.business_id == current_user.business_id)
        .group_by(WhatsAppMessage.extracted_intent)
    )
    intent_dist = {row.extracted_intent: row.count for row in intent_result}

    return {"sentiment": sentiment_dist, "intent": intent_dist}
