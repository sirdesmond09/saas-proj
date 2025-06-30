from app.models.audit import AuditLog
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime


async def log_audit(
    db: AsyncSession,
    user: str,
    action: str,
    entity: str,
    entity_id: int,
    details: dict = None,
):
    audit = AuditLog(
        user=user,
        action=action,
        entity=entity,
        entity_id=entity_id,
        timestamp=datetime.utcnow(),
        details=details,
    )
    db.add(audit)
    await db.commit()
