import hashlib
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from jose import JWTError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.modules.auth.model import Usuario, UsuarioRol
from app.modules.refreshtokens.model import RefreshToken
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.core.config import settings


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def login(email: str, password: str, session: AsyncSession):
    result = await session.exec(
        select(Usuario).where(Usuario.email == email, Usuario.deleted_at.is_(None))
    )
    user = result.first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")

    roles_result = await session.exec(
        select(UsuarioRol).where(UsuarioRol.usuario_id == user.id)
    )
    roles = [ur.rol_codigo for ur in roles_result.all()]

    payload = {"sub": str(user.id), "email": user.email, "roles": roles}
    access_token = create_access_token(payload)
    refresh_token = create_refresh_token(payload)

    token_hash = _hash_token(refresh_token)
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    session.add(RefreshToken(usuario_id=user.id, token_hash=token_hash, expires_at=expires_at))
    await session.commit()

    return access_token, refresh_token


async def refresh(token: str, session: AsyncSession):
    try:
        payload = decode_refresh_token(token)
        if payload.get("type") != "refresh":
            raise ValueError
    except (JWTError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token inválido")

    token_hash = _hash_token(token)
    result = await session.exec(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.utcnow(),
        )
    )
    db_token = result.first()
    if not db_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token revocado o expirado")

    db_token.revoked_at = datetime.utcnow()

    user = await session.get(Usuario, db_token.usuario_id)
    roles_result = await session.exec(
        select(UsuarioRol).where(UsuarioRol.usuario_id == user.id)
    )
    roles = [ur.rol_codigo for ur in roles_result.all()]

    new_payload = {"sub": str(user.id), "email": user.email, "roles": roles}
    new_access = create_access_token(new_payload)
    new_refresh = create_refresh_token(new_payload)

    new_hash = _hash_token(new_refresh)
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    session.add(RefreshToken(usuario_id=user.id, token_hash=new_hash, expires_at=expires_at))
    await session.commit()

    return new_access, new_refresh


async def logout(token: str, session: AsyncSession):
    try:
        decode_refresh_token(token)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")

    token_hash = _hash_token(token)
    result = await session.exec(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    db_token = result.first()
    if db_token and not db_token.revoked_at:
        db_token.revoked_at = datetime.utcnow()
        await session.commit()
