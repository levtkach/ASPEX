from datetime import date, time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Booking, RestaurantTable


class TableRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, tabel_id: str):
        result = await self._session.execute(
            select(RestaurantTable).where(RestaurantTable.id == tabel_id)
        )
        return result.scalar_one_or_none()

    async def get_all_tables(self):
        result = await self._session.execute(
            select(RestaurantTable).order_by(RestaurantTable.capacity, RestaurantTable.name)
        )
        return list(result.scalars().all())

    async def get_booked_table_ids_for_slot(self, booking_date: date, start_time: time):
        result = await self._session.execute(
            select(Booking.table_id).where(
                Booking.booking_date == booking_date,
                Booking.start_time == start_time,
                Booking.status == "active",
            )
        )
        return set(result.scalars().all())
