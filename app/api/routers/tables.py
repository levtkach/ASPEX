from datetime import date, time

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_session
from app.models import User
from app.schemas.table_schema import TableResponse
from app.services.table_service import TableService

router = APIRouter(prefix="/tables", tags=["tables"])


def get_table_service(session: AsyncSession = Depends(get_session)):
    return TableService(session)


@router.get("/available", response_model=list[TableResponse])
async def get_available_tables(
    date_param: date = Query(..., alias="date"),
    time_param: time = Query(..., alias="time"),
    current_user: User = Depends(get_current_user),
    service: TableService = Depends(get_table_service),
):
    tables = await service.get_available_tables(date_param, time_param)
    return [TableResponse.model_validate(tbl) for tbl in tables]
