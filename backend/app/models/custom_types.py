"""
Business Brain — Custom SQLAlchemy Column Types
VectorType: pgvector on PostgreSQL, JSON-serialized float list on SQLite.
"""
from __future__ import annotations

import json
from typing import Any, Optional

from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

from config import settings


class VectorType(TypeDecorator):
    """
    Stores a list of floats as a vector.
    - PostgreSQL: uses pgvector VECTOR(dim) natively.
    - SQLite: serialises to JSON text, deserialises back to list[float].
    """

    impl = Text
    cache_ok = True

    def __init__(self, dim: int = 768, *args, **kwargs):
        self.dim = dim
        super().__init__(*args, **kwargs)

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            try:
                from pgvector.sqlalchemy import Vector  # type: ignore
                return dialect.type_descriptor(Vector(self.dim))
            except ImportError:
                pass
        return dialect.type_descriptor(Text())

    def process_bind_param(self, value: Optional[list], dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value  # pgvector handles list natively
        return json.dumps(value)

    def process_result_value(self, value: Any, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value  # pgvector returns list
        if isinstance(value, str):
            return json.loads(value)
        return value
