from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import check_database_connection, get_db


router = APIRouter()


@router.get("")
async def healthcheck(db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    await check_database_connection(db)
    return {"status": "ok", "database": "ok"}
