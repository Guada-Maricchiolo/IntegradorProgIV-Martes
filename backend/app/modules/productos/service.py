import math
from datetime import datetime
from typing import Optional
from fastapi import HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.modules.productos.repository import InsumoRepository
from app.modules.productos.schemas import InsumoCreate, InsumoUpdate, InsumoResponse, InsumosPage


async def list_insumos(
    session: AsyncSession,
    nombre: Optional[str],
    es_alergeno: Optional[bool],
    activo: Optional[bool],
    page: int,
    page_size: int,
) -> InsumosPage:
    repo = InsumoRepository(session)
    items, total = await repo.list_filtered(nombre, es_alergeno, activo, page, page_size)
    return InsumosPage(
        items=[InsumoResponse.from_orm_model(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=max(1, math.ceil(total / page_size)),
    )


async def get_insumo(session: AsyncSession, insumo_id: int) -> InsumoResponse:
    repo = InsumoRepository(session)
    insumo = await repo.get_by_id(insumo_id)
    if not insumo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Insumo no encontrado")
    return InsumoResponse.from_orm_model(insumo)


async def create_insumo(session: AsyncSession, data: InsumoCreate) -> InsumoResponse:
    repo = InsumoRepository(session)
    if await repo.get_by_nombre(data.nombre):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un insumo con ese nombre")
    from app.modules.productos.model import Ingrediente
    insumo = Ingrediente(**data.model_dump())
    await repo.add(insumo)
    await session.commit()
    await session.refresh(insumo)
    return InsumoResponse.from_orm_model(insumo)


async def update_insumo(session: AsyncSession, insumo_id: int, data: InsumoUpdate) -> InsumoResponse:
    repo = InsumoRepository(session)
    insumo = await repo.get_by_id(insumo_id)
    if not insumo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Insumo no encontrado")
    if insumo.deleted_at:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No se puede modificar un insumo inactivo")

    changes = data.model_dump(exclude_none=True)
    if "nombre" in changes and await repo.get_nombre_duplicado(changes["nombre"], insumo_id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un insumo con ese nombre")

    for k, v in changes.items():
        setattr(insumo, k, v)
    insumo.updated_at = datetime.utcnow()
    await session.commit()
    await session.refresh(insumo)
    return InsumoResponse.from_orm_model(insumo)


async def delete_insumo(session: AsyncSession, insumo_id: int) -> None:
    repo = InsumoRepository(session)
    insumo = await repo.get_by_id(insumo_id)
    if not insumo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Insumo no encontrado")
    if insumo.deleted_at:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El insumo ya está inactivo")
    insumo.deleted_at = datetime.utcnow()
    insumo.updated_at = datetime.utcnow()
    await session.commit()


async def reactivate_insumo(session: AsyncSession, insumo_id: int) -> InsumoResponse:
    repo = InsumoRepository(session)
    insumo = await repo.get_by_id(insumo_id)
    if not insumo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Insumo no encontrado")
    if not insumo.deleted_at:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El insumo ya está activo")
    insumo.deleted_at = None
    insumo.updated_at = datetime.utcnow()
    await session.commit()
    await session.refresh(insumo)
    return InsumoResponse.from_orm_model(insumo)
