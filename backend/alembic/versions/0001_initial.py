"""initial

Revision ID: 0001
Revises:
Create Date: 2026-04-29

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
import sqlmodel

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "rol",
        sa.Column("codigo", sqlmodel.AutoString(length=20), primary_key=True),
        sa.Column("nombre", sqlmodel.AutoString(length=50), nullable=False, unique=True),
        sa.Column("descripcion", sa.Text, nullable=True),
    )

    op.create_table(
        "usuario",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("nombre", sqlmodel.AutoString(length=80), nullable=False),
        sa.Column("apellido", sqlmodel.AutoString(length=80), nullable=False),
        sa.Column("email", sqlmodel.AutoString(length=254), nullable=False, unique=True),
        sa.Column("celular", sqlmodel.AutoString(length=20), nullable=True),
        sa.Column("password_hash", sqlmodel.AutoString(length=60), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
    )
    op.create_index("ix_usuario_email", "usuario", ["email"])

    op.create_table(
        "usuario_rol",
        sa.Column("usuario_id", sa.BigInteger, sa.ForeignKey("usuario.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("rol_codigo", sqlmodel.AutoString(length=20), sa.ForeignKey("rol.codigo", ondelete="RESTRICT"), primary_key=True),
        sa.Column("asignado_por_id", sa.BigInteger, sa.ForeignKey("usuario.id", ondelete="SET NULL"), nullable=True),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False),
    )

    op.create_table(
        "refresh_token",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("usuario_id", sa.BigInteger, sa.ForeignKey("usuario.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sqlmodel.AutoString(length=64), nullable=False, unique=True),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False),
    )

    op.create_table(
        "ingrediente",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("nombre", sqlmodel.AutoString(length=100), nullable=False, unique=True),
        sa.Column("descripcion", sa.Text, nullable=True),
        sa.Column("es_alergeno", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("ingrediente")
    op.drop_table("refresh_token")
    op.drop_table("usuario_rol")
    op.drop_index("ix_usuario_email", "usuario")
    op.drop_table("usuario")
    op.drop_table("rol")
