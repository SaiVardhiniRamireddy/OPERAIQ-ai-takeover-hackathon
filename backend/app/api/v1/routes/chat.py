"""Business Brain — AI COO Chat Routes (SSE Streaming)"""
from __future__ import annotations

import json
from typing import Annotated, List

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from app.core.dependencies import get_current_user
from app.models.models import ChatMessage, User
from app.schemas.schemas import ChatMessageOut
from app.services.ai.orchestrator import stream_response
from app.services.ai.rag_pipeline import generate_embedding

router = APIRouter()


@router.get("/chat/ask")
async def ask(
    message: str = Query(..., min_length=1, max_length=2000),
    current_user: Annotated[User, Depends(get_current_user)] = None,
    db: Annotated[AsyncSession, Depends(get_db)] = None,
):
    """SSE streaming endpoint. Returns text/event-stream."""

    # Fetch last 10 messages as conversation history
    history_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.business_id == current_user.business_id)
        .order_by(ChatMessage.created_at.desc())
        .limit(10)
    )
    history = [
        {"role": m.role, "content": m.content}
        for m in reversed(history_result.scalars().all())
    ]

    # Save the user's message
    user_msg = ChatMessage(
        business_id=current_user.business_id,
        user_id=current_user.id,
        role="user",
        content=message,
    )
    db.add(user_msg)
    await db.commit()

    async def event_stream():
        full_response = ""
        try:
            async for chunk in stream_response(message, current_user.business_id, history):
                full_response += chunk
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            # Save assistant response
            embedding = await generate_embedding(full_response)
            assistant_msg = ChatMessage(
                business_id=current_user.business_id,
                user_id=current_user.id,
                role="assistant",
                content=full_response,
                embedding=embedding,
            )

            # Use a fresh sync session since we're in a generator
            from database import SyncSessionLocal
            sync_db = SyncSessionLocal()
            try:
                sync_db.add(assistant_msg)
                sync_db.commit()
            finally:
                sync_db.close()

            yield f"data: {json.dumps({'done': True, 'total': full_response})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/chat/history", response_model=List[ChatMessageOut])
async def chat_history(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(50, ge=1, le=200),
):
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.business_id == current_user.business_id)
        .order_by(ChatMessage.created_at.asc())
        .limit(limit)
    )
    return result.scalars().all()
