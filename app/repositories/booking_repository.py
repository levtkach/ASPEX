from datetime import date, time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Booking


class BookingRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, booking_id: str):
        result = await self._session.execute(
            select(Booking).options(selectinload(Booking.table)).where(Booking.id == booking_id)
        )
        return result.scalar_one_or_none()

    async def get_active_and_future_by_user(self, user_id: str):
        today = date.today()
        result = await self._session.execute(
            select(Booking)
            .options(selectinload(Booking.table))
            .where(
                Booking.user_id == user_id,
                Booking.status == "active",
                Booking.booking_date >= today,
            )
            .order_by(Booking.booking_date, Booking.start_time)
        )
        return list(result.scalars().all())

    async def add(self, booking: Booking):
        self._session.add(booking)
        await self._session.flush()
        await self._session.refresh(booking)
        return booking

    async def is_table_available_for_slot(
        self,
        table_id: str,
        booking_date: date,
        start_time: time,
        exclude_book_id: str | None = None,
    ):
        q = select(Booking.id).where(
            Booking.table_id == table_id,
            Booking.booking_date == booking_date,
            Booking.start_time == start_time,
            Booking.status == "active",
        )
        if exclude_book_id:
            q = q.where(Booking.id != exclude_book_id)
        result = await self._session.execute(q)
        return result.scalar_one_or_none() is None
