from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.session import get_db
from app.models.user import User
from app.core.deps import get_current_user
from app.services.audit import log_audit
from pydantic import BaseModel


router = APIRouter(prefix="/users", tags=["users"])


class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    organization_id: int


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    tenant_id: int
    organization_id: int

    class Config:
        orm_mode = True


@router.get("/", response_model=list[UserOut])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(User).where(User.tenant_id == current_user["tenant_id"])
    )
    return result.scalars().all()


@router.post("/", response_model=UserOut)
async def create_user(
    user: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    from app.core.security import get_password_hash
    new_user = User(
        username=user.username,
        hashed_password=get_password_hash(user.password),
        role=user.role,
        tenant_id=current_user["tenant_id"],
        organization_id=user.organization_id,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    await log_audit(
        db,
        user=current_user["sub"],
        action="create",
        entity="User",
        entity_id=new_user.id,
        details={"username": user.username, "role": user.role},
    )
    return new_user


@router.get("/{user_id}", response_model=UserOut)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(User).where(
            User.id == user_id,
            User.tenant_id == current_user["tenant_id"]
        )
    )
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: int,
    user: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    from app.core.security import get_password_hash
    result = await db.execute(
        select(User).where(
            User.id == user_id,
            User.tenant_id == current_user["tenant_id"]
        )
    )
    db_user = result.scalars().first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    db_user.username = user.username
    db_user.hashed_password = get_password_hash(user.password)
    db_user.role = user.role
    db_user.organization_id = user.organization_id
    await db.commit()
    await db.refresh(db_user)
    await log_audit(
        db,
        user=current_user["sub"],
        action="update",
        entity="User",
        entity_id=db_user.id,
        details={"username": user.username, "role": user.role},
    )
    return db_user


@router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(User).where(
            User.id == user_id,
            User.tenant_id == current_user["tenant_id"]
        )
    )
    db_user = result.scalars().first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    await db.delete(db_user)
    await db.commit()
    await log_audit(
        db,
        user=current_user["sub"],
        action="delete",
        entity="User",
        entity_id=user_id,
        details=None,
    ) 