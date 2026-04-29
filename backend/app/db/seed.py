import asyncio
from datetime import datetime
from sqlmodel import select
from app.db.session import AsyncSessionLocal
from app.modules.auth.model import Rol, Usuario, UsuarioRol
from app.core.security import hash_password


async def seed():
    async with AsyncSessionLocal() as session:
        roles = [
            Rol(codigo="ADMIN", nombre="Administrador", descripcion="Acceso total sin restricciones"),
            Rol(codigo="STOCK", nombre="Stock", descripcion="Actualiza stock y disponible"),
            Rol(codigo="PEDIDOS", nombre="Pedidos", descripcion="Avanza estados CONFIRMADO→ENTREGADO"),
            Rol(codigo="CLIENT", nombre="Cliente", descripcion="Opera solo sus propios datos"),
        ]
        for rol in roles:
            existing = await session.get(Rol, rol.codigo)
            if not existing:
                session.add(rol)
        await session.commit()

        result = await session.exec(select(Usuario).where(Usuario.email == "admin@foodstore.com"))
        admin = result.first()
        if not admin:
            admin = Usuario(
                nombre="Admin",
                apellido="FoodStore",
                email="admin@foodstore.com",
                password_hash=hash_password("Admin1234!"),
            )
            session.add(admin)
            await session.commit()
            await session.refresh(admin)

            session.add(UsuarioRol(
                usuario_id=admin.id,
                rol_codigo="ADMIN",
                created_at=datetime.utcnow(),
            ))
            await session.commit()

        print("Seed completado.")


if __name__ == "__main__":
    asyncio.run(seed())
