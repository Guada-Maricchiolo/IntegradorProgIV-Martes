from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel


def now_utc() -> datetime:
    return datetime.utcnow()


class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_token"

    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id")
    token_hash: str = Field(max_length=64, unique=True)
    expires_at: datetime
    revoked_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=now_utc)
