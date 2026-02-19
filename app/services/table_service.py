from datetime import date, time

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.messages import MSG_INVALID_SLOT_EXAMPLE, MSG_PAST_SLOT_TABLES
from app.core.restaurant_rules import is_slot_in_past, is_valid_slot_start
from app.repositories.table_repository import TableRepository


class TableService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._repo = TableRepository(session)

    async def get_available_tables(self, booking_date: date, start_time: time):
        if not is_valid_slot_start(start_time):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_INVALID_SLOT_EXAMPLE)
        if is_slot_in_past(booking_date, start_time):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_PAST_SLOT_TABLES)
        all_tables = await self._repo.get_all_tables()
        booked = await self._repo.get_booked_table_ids_for_slot(booking_date, start_time)
        return [tbl for tbl in all_tables if tbl.id not in booked]
