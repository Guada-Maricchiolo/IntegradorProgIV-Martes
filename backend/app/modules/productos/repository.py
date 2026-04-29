from typing import Optional
from sqlmodel import select, func, col
from sqlmodel.ext.asyncio.session import AsyncSession
from app.core.repository import BaseRepository
from app.modules.productos.model import Ingrediente


class InsumoRepository(BaseRepository[Ingrediente]):
    def __init__(self, session: AsyncSession):
        super().__init__(Ingrediente, session)

    async def get_by_nombre(self, nombre: str) -> Optional[Ingrediente]:
        result = await self.session.exec(
            select(Ingrediente).where(Ingrediente.nombre == nombre)
        )
        return result.first()

    async def get_nombre_duplicado(self, nombre: str, exclude_id: int) -> Optional[Ingrediente]:
        result = await self.session.exec(
            select(Ingrediente).where(
                Ingrediente.nombre == nombre,
                Ingrediente.id != exclude_id,
            )
        )
        return result.first()

    async def list_filtered(
        self,
        nombre: Optional[str],
        es_alergeno: Optional[bool],
        activo: Optional[bool],
        page: int,
        page_size: int,
    ) -> tuple[list[Ingrediente], int]:
        query = select(Ingrediente)
        count_q = select(func.count(col(Ingrediente.id)))

        if nombre:
            query = query.where(Ingrediente.nombre.ilike(f"%{nombre}%"))
            count_q = count_q.where(Ingrediente.nombre.ilike(f"%{nombre}%"))
        if es_alergeno is not None:
            query = query.where(Ingrediente.es_alergeno == es_alergeno)
            count_q = count_q.where(Ingrediente.es_alergeno == es_alergeno)
        if activo is True:
            query = query.where(Ingrediente.deleted_at.is_(None))
            count_q = count_q.where(Ingrediente.deleted_at.is_(None))
        elif activo is False:
            query = query.where(Ingrediente.deleted_at.is_not(None))
            count_q = count_q.where(Ingrediente.deleted_at.is_not(None))

        total_r = await self.session.exec(count_q)
        total = total_r.one()

        query = query.order_by(Ingrediente.nombre).offset((page - 1) * page_size).limit(page_size)
        result = await self.session.exec(query)
        return result.all(), total
