from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.messages import (
    MSG_BOOKING_ALREADY_CANCELLED,
    MSG_BOOKING_CANCELLED_UPDATE,
    MSG_BOOKING_NOT_FOUND,
    MSG_CANCEL_TOO_LATE,
    MSG_INVALID_SLOT,
    MSG_PAST_SLOT_BOOKING,
    MSG_PAST_SLOT_UPDATE,
    MSG_TABLE_BUSY,
    MSG_TABLE_NOT_FOUND,
)
from app.core.restaurant_rules import is_slot_in_past, is_valid_slot_start
from app.models import Booking, BookingStatus
from app.repositories.booking_repository import BookingRepository
from app.repositories.table_repository import TableRepository
from app.schemas.booking_schema import BookingCreate, BookingUpdate


class BookingService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._booking_repo = BookingRepository(session)
        self._table_repo = TableRepository(session)

    async def create_booking(self, user_id: str, body: BookingCreate):
        if not is_valid_slot_start(body.time):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_INVALID_SLOT)
        if is_slot_in_past(body.date, body.time):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_PAST_SLOT_BOOKING)
        tbl = await self._table_repo.get_by_id(body.table_id)
        if not tbl:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail=MSG_TABLE_NOT_FOUND)
        if not await self._booking_repo.is_table_available_for_slot(
            body.table_id, body.date, body.time
        ):
            raise HTTPException(status.HTTP_409_CONFLICT, detail=MSG_TABLE_BUSY)
        uid = user_id
        booking = Booking(
            user_id=uid,
            table_id=body.table_id,
            booking_date=body.date,
            start_time=body.time,
            status=BookingStatus.ACTIVE,
        )
        return await self._booking_repo.add(booking)

    async def list_my_bookings(self, user_id: str):
        return await self._booking_repo.get_active_and_future_by_user(user_id)

    async def get_booking_for_user(self, booking_id: str, user_id: str):
        b = await self._booking_repo.get_by_id(booking_id)
        if not b or b.user_id != user_id:
            return None
        return b

    async def update_booking(self, booking_id: str, user_id: str, body: BookingUpdate):
        booking = await self.get_booking_for_user(booking_id, user_id)
        if not booking:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail=MSG_BOOKING_NOT_FOUND)
        if booking.status != BookingStatus.ACTIVE:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_BOOKING_CANCELLED_UPDATE)
        if not is_valid_slot_start(body.time):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_INVALID_SLOT)
        if is_slot_in_past(body.date, body.time):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_PAST_SLOT_UPDATE)
        if not await self._booking_repo.is_table_available_for_slot(
            booking.table_id, body.date, body.time, exclude_book_id=booking_id
        ):
            raise HTTPException(status.HTTP_409_CONFLICT, detail=MSG_TABLE_BUSY)
        booking.booking_date = body.date
        booking.start_time = body.time
        await self._session.flush()
        await self._session.refresh(booking)
        return booking

    async def cancel_booking(self, booking_id: str, user_id: str):
        booking = await self.get_booking_for_user(booking_id, user_id)
        if not booking:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail=MSG_BOOKING_NOT_FOUND)
        if booking.status != BookingStatus.ACTIVE:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=MSG_BOOKING_ALREADY_CANCELLED)
        settings = get_settings()
        booking_dt = datetime.combine(booking.booking_date, booking.start_time, tzinfo=timezone.utc)
        cutoff = datetime.now(timezone.utc).timestamp() + settings.cancel_cutoff_minutes * 60
        if booking_dt.timestamp() < cutoff:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                detail=MSG_CANCEL_TOO_LATE.format(settings.cancel_cutoff_minutes),
            )
        booking.status = BookingStatus.CANCELLED
        await self._session.flush()
