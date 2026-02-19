from __future__ import annotations

from datetime import date, time
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from app.models.booking import Booking


class BookingCreate(BaseModel):
    table_id: str = Field(..., min_length=1)
    date: date
    time: time


class BookingUpdate(BaseModel):
    date: date
    time: time


class BookingResponse(BaseModel):
    id: str
    table_id: str
    booking_date: date
    start_time: time
    status: str
    table_name: str
    table_capacity: int

    @classmethod
    def from_booking(cls, booking: "Booking") -> "BookingResponse":
        table = booking.table
        return cls(
            id=booking.id,
            table_id=booking.table_id,
            booking_date=booking.booking_date,
            start_time=booking.start_time,
            status=booking.status,
            table_name=table.name if table else "",
            table_capacity=table.capacity if table else 0,
        )
