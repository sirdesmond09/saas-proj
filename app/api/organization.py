from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.session import get_db
from app.models.tenant import Organization
from app.core.deps import get_current_user
from app.services.audit import log_audit
from pydantic import BaseModel


router = APIRouter(prefix="/organizations", tags=["organizations"])


class OrganizationCreate(BaseModel):
    name: str


class OrganizationOut(BaseModel):
    id: int
    name: str
    tenant_id: int

    class Config:
        orm_mode = True


@router.get("/", response_model=list[OrganizationOut])
async def list_organizations(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Organization).where(
            Organization.tenant_id == current_user["tenant_id"]
        )
    )
    return result.scalars().all()


@router.post("/", response_model=OrganizationOut)
async def create_organization(
    org: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    new_org = Organization(name=org.name, tenant_id=current_user["tenant_id"])
    db.add(new_org)
    await db.commit()
    await db.refresh(new_org)
    await log_audit(
        db,
        user=current_user["sub"],
        action="create",
        entity="Organization",
        entity_id=new_org.id,
        details={"name": org.name},
    )
    return new_org


@router.get("/{org_id}", response_model=OrganizationOut)
async def get_organization(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Organization).where(
            Organization.id == org_id,
            Organization.tenant_id == current_user["tenant_id"]
        )
    )
    org = result.scalars().first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.put("/{org_id}", response_model=OrganizationOut)
async def update_organization(
    org_id: int,
    org: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Organization).where(
            Organization.id == org_id,
            Organization.tenant_id == current_user["tenant_id"]
        )
    )
    db_org = result.scalars().first()
    if not db_org:
        raise HTTPException(status_code=404, detail="Organization not found")
    db_org.name = org.name
    await db.commit()
    await db.refresh(db_org)
    await log_audit(
        db,
        user=current_user["sub"],
        action="update",
        entity="Organization",
        entity_id=db_org.id,
        details={"name": org.name},
    )
    return db_org


@router.delete("/{org_id}", status_code=204)
async def delete_organization(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Organization).where(
            Organization.id == org_id,
            Organization.tenant_id == current_user["tenant_id"]
        )
    )
    db_org = result.scalars().first()
    if not db_org:
        raise HTTPException(status_code=404, detail="Organization not found")
    await db.delete(db_org)
    await db.commit()
    await log_audit(
        db,
        user=current_user["sub"],
        action="delete",
        entity="Organization",
        entity_id=org_id,
        details=None,
    ) 