from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.session import get_db
from app.models.user import User
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
)
from pydantic import BaseModel


router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str
    tenant_id: int
    organization_id: int


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(User.username == request.username)
    )
    user = result.scalars().first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_access_token(
        {"sub": user.username, "role": user.role, "tenant_id": user.tenant_id}
    )
    return TokenResponse(access_token=token)


@router.post("/register", response_model=TokenResponse)
async def register(request: RegisterRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(User.username == request.username)
    )
    if result.scalars().first():
        raise HTTPException(
            status_code=400, detail="Username already registered"
        )
    user = User(
        username=request.username,
        hashed_password=get_password_hash(request.password),
        role=request.role,
        tenant_id=request.tenant_id,
        organization_id=request.organization_id,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    token = create_access_token(
        {"sub": user.username, "role": user.role, "tenant_id": user.tenant_id}
    )
    return TokenResponse(access_token=token) 