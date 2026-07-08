"""
Business Brain — RAG Pipeline
Handles embedding generation and similarity search.
- Gemini text-embedding-004 (primary)
- OpenAI text-embedding-3-small (fallback)
- Numpy cosine similarity (SQLite dev fallback)
"""
from __future__ import annotations

import json
import math
from typing import Optional

from config import settings


def cosine_similarity_numpy(a: list[float], b: list[float]) -> float:
    """Pure-Python cosine similarity (no numpy required for small lists)."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


async def generate_embedding(text: str) -> Optional[list[float]]:
    """Generate a text embedding vector. Returns None if no API keys configured."""
    if not text or not text.strip():
        return None

    if settings.ai_mode == "gemini":
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            result = genai.embed_content(
                model="models/text-embedding-004",
                content=text,
                task_type="RETRIEVAL_DOCUMENT",
            )
            return result["embedding"]
        except Exception:
            pass

    if settings.ai_mode in ("openai", "gemini"):  # openai fallback
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            response = await client.embeddings.create(
                model="text-embedding-3-small",
                input=text,
            )
            return response.data[0].embedding
        except Exception:
            pass

    return None  # Simulation mode: no embeddings


async def similarity_search(
    query_text: str,
    business_id: str,
    top_k: int = 5,
) -> list[dict]:
    """
    Retrieves top-k similar chat messages for RAG context.
    Uses pgvector cosine search on Postgres, numpy fallback on SQLite.
    """
    from database import SyncSessionLocal
    from app.models.models import ChatMessage
    from sqlalchemy import select

    query_embedding = await generate_embedding(query_text)
    db = SyncSessionLocal()

    try:
        if query_embedding is None:
            # No embedding available — return recent messages as context
            result = db.execute(
                select(ChatMessage)
                .where(ChatMessage.business_id == business_id)
                .order_by(ChatMessage.created_at.desc())
                .limit(top_k)
            )
            messages = result.scalars().all()
            return [{"content": m.content, "role": m.role, "score": 1.0} for m in messages]

        if settings.is_postgres:
            # pgvector native search
            from pgvector.sqlalchemy import Vector
            result = db.execute(
                select(ChatMessage, ChatMessage.embedding.cosine_distance(query_embedding).label("dist"))
                .where(ChatMessage.business_id == business_id, ChatMessage.embedding.is_not(None))
                .order_by("dist")
                .limit(top_k)
            )
            rows = result.all()
            return [{"content": r.ChatMessage.content, "role": r.ChatMessage.role, "score": 1 - r.dist} for r in rows]

        else:
            # SQLite: fetch all embeddings, compute similarity in Python
            result = db.execute(
                select(ChatMessage).where(
                    ChatMessage.business_id == business_id,
                    ChatMessage.embedding.is_not(None),
                )
            )
            messages = result.scalars().all()
            scored = []
            for m in messages:
                emb = m.embedding if isinstance(m.embedding, list) else json.loads(m.embedding or "[]")
                if emb:
                    score = cosine_similarity_numpy(query_embedding, emb)
                    scored.append({"content": m.content, "role": m.role, "score": score})
            scored.sort(key=lambda x: x["score"], reverse=True)
            return scored[:top_k]

    finally:
        db.close()
