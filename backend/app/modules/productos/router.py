from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from app.db.session import get_session
from app.core.dependencies import get_current_user
from app.modules.productos import service
from app.modules.productos.schemas import InsumoCreate, InsumoUpdate, InsumoResponse, InsumosPage

router = APIRouter(prefix="/insumos", tags=["insumos"])


@router.get("", response_model=InsumosPage)
async def list_insumos(
    nombre: Optional[str] = Query(None),
    es_alergeno: Optional[bool] = Query(None),
    activo: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return await service.list_insumos(session, nombre, es_alergeno, activo, page, page_size)


@router.get("/{insumo_id}", response_model=InsumoResponse)
async def get_insumo(
    insumo_id: int,
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return await service.get_insumo(session, insumo_id)


@router.post("", response_model=InsumoResponse, status_code=201)
async def create_insumo(
    body: InsumoCreate,
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return await service.create_insumo(session, body)


@router.patch("/{insumo_id}", response_model=InsumoResponse)
async def update_insumo(
    insumo_id: int,
    body: InsumoUpdate,
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return await service.update_insumo(session, insumo_id, body)


@router.delete("/{insumo_id}", status_code=204)
async def delete_insumo(
    insumo_id: int,
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    await service.delete_insumo(session, insumo_id)


@router.patch("/{insumo_id}/reactivar", response_model=InsumoResponse)
async def reactivate_insumo(
    insumo_id: int,
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return await service.reactivate_insumo(session, insumo_id)
