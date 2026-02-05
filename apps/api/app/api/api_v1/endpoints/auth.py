from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_refresh_token,
    verify_password,
)
from app.db.session import get_session
from app.models.token import RefreshToken
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse, RefreshRequest, LogoutRequest
from app.services.audit import log_event
from app.utils.rate_limit import RateLimiter

router = APIRouter()

login_rate_limiter = RateLimiter(settings.LOGIN_RATE_LIMIT_PER_MINUTE, 60)


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    client_ip = request.client.host if request.client else "unknown"
    if not login_rate_limiter.allow(client_ip):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many attempts")

    result = await session.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token(str(user.id))
    refresh_token = create_refresh_token(str(user.id))

    token_hash = hash_refresh_token(refresh_token)
    refresh = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    user.last_login_at = datetime.now(timezone.utc)

    session.add(refresh)
    await session.commit()

    await log_event(
        session=session,
        action="login",
        entity_type="user",
        entity_id=user.id,
        user_id=user.id,
        request=request,
    )
    if settings.LOGIN_ALERTS_ENABLED:
        await log_event(
            session=session,
            action="login_alert",
            entity_type="user",
            entity_id=user.id,
            user_id=user.id,
            request=request,
            detail={"message": "Login alert triggered"},
        )

    return TokenResponse(access_token=access_token, refresh_token=refresh_token, user=user)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_tokens(
    payload: RefreshRequest,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    try:
        decoded = decode_token(payload.refresh_token)
    except TokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    if decoded.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    user_id = int(decoded.get("sub"))
    token_hash = hash_refresh_token(payload.refresh_token)
    result = await session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash, RefreshToken.user_id == user_id)
    )
    token_row = result.scalar_one_or_none()
    if not token_row or token_row.revoked_at:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token revoked")
    if token_row.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")

    new_access = create_access_token(str(user_id))
    new_refresh = create_refresh_token(str(user_id))

    token_row.revoked_at = datetime.now(timezone.utc)
    session.add(
        RefreshToken(
            user_id=user_id,
            token_hash=hash_refresh_token(new_refresh),
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )
    )

    result_user = await session.execute(select(User).where(User.id == user_id))
    user = result_user.scalar_one()

    await session.commit()

    return TokenResponse(access_token=new_access, refresh_token=new_refresh, user=user)


@router.post("/logout")
async def logout(payload: LogoutRequest, session: AsyncSession = Depends(get_session)) -> dict:
    token_hash = hash_refresh_token(payload.refresh_token)
    result = await session.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    token_row = result.scalar_one_or_none()
    if token_row and not token_row.revoked_at:
        token_row.revoked_at = datetime.now(timezone.utc)
        await session.commit()
    return {"status": "ok"}
