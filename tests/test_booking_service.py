from datetime import date, datetime, time, timedelta, timezone
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import HTTPException

from app.core.messages import (
    MSG_BOOKING_ALREADY_CANCELLED,
    MSG_CANCEL_TOO_LATE,
    MSG_INVALID_SLOT,
    MSG_TABLE_BUSY,
    MSG_TABLE_NOT_FOUND,
)
from app.models import Booking, BookingStatus, RestaurantTable
from app.schemas.booking_schema import BookingCreate
from app.services.booking_service import BookingService


@pytest.fixture
def mock_session():
    return AsyncMock()


@pytest.fixture
def booking_service(mock_session):
    return BookingService(mock_session)


@pytest.fixture
def valid_slot_time():
    return time(14, 0, 0)


@pytest.fixture
def table_id():
    return "table-1"


@pytest.fixture
def user_id():
    return "user-1"


@pytest.fixture
def booking_create(table_id, valid_slot_time):
    return BookingCreate(table_id=table_id, date=date(2026, 3, 15), time=valid_slot_time)


@pytest.mark.asyncio
async def test_create_booking_invalid_slot_raises_400(
    booking_service,
    user_id,
    table_id,
):
    body = BookingCreate(
        table_id=table_id,
        date=date(2026, 3, 15),
        time=time(13, 0, 0),
    )
    with pytest.raises(HTTPException) as exc_info:
        await booking_service.create_booking(user_id, body)
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == MSG_INVALID_SLOT


@pytest.mark.asyncio
async def test_create_booking_table_not_found_raises_404(
    booking_service,
    user_id,
    booking_create,
):
    booking_service._table_repo.get_by_id = AsyncMock(return_value=None)
    booking_service._booking_repo.is_table_available_for_slot = AsyncMock(return_value=True)

    with pytest.raises(HTTPException) as exc_info:
        await booking_service.create_booking(user_id, booking_create)
    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == MSG_TABLE_NOT_FOUND


@pytest.mark.asyncio
async def test_create_booking_table_already_booked_raises_409(
    booking_service,
    user_id,
    booking_create,
    table_id,
):
    table = RestaurantTable(id=table_id, capacity=2, name="T1")
    booking_service._table_repo.get_by_id = AsyncMock(return_value=table)
    booking_service._booking_repo.is_table_available_for_slot = AsyncMock(return_value=False)

    with pytest.raises(HTTPException) as exc_info:
        await booking_service.create_booking(user_id, booking_create)
    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == MSG_TABLE_BUSY


@pytest.mark.asyncio
async def test_create_booking_success_returns_booking(
    booking_service,
    mock_session,
    user_id,
    booking_create,
    table_id,
):
    table = RestaurantTable(id=table_id, capacity=2, name="T1")
    created = Booking(
        id="booking-1",
        user_id=user_id,
        table_id=table_id,
        booking_date=booking_create.date,
        start_time=booking_create.time,
        status=BookingStatus.ACTIVE,
    )
    booking_service._table_repo.get_by_id = AsyncMock(return_value=table)
    booking_service._booking_repo.is_table_available_for_slot = AsyncMock(return_value=True)
    booking_service._booking_repo.add = AsyncMock(return_value=created)

    result = await booking_service.create_booking(user_id, booking_create)

    assert result.id == "booking-1"
    assert result.user_id == user_id
    assert result.table_id == table_id
    assert result.status == BookingStatus.ACTIVE
    booking_service._booking_repo.add.assert_called_once()


@pytest.mark.asyncio
async def test_cancel_booking_not_found_raises_404(
    booking_service,
    user_id,
):
    booking_service.get_booking_for_user = AsyncMock(return_value=None)

    with pytest.raises(HTTPException) as exc_info:
        await booking_service.cancel_booking("booking-1", user_id)
    assert exc_info.value.status_code == 404


@pytest.mark.asyncio
async def test_cancel_booking_already_cancelled_raises_400(
    booking_service,
    user_id,
):
    booking = Booking(
        id="b1",
        user_id=user_id,
        table_id="t1",
        booking_date=date(2026, 4, 1),
        start_time=time(18, 0, 0),
        status=BookingStatus.CANCELLED,
    )
    booking_service.get_booking_for_user = AsyncMock(return_value=booking)

    with pytest.raises(HTTPException) as exc_info:
        await booking_service.cancel_booking("b1", user_id)
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == MSG_BOOKING_ALREADY_CANCELLED


@pytest.mark.asyncio
async def test_cancel_booking_too_late_raises_400(
    booking_service,
    mock_session,
    user_id,
):
    soon = datetime.now(timezone.utc) + timedelta(minutes=30)
    booking = Booking(
        id="b1",
        user_id=user_id,
        table_id="t1",
        booking_date=soon.date(),
        start_time=soon.time(),
        status=BookingStatus.ACTIVE,
    )
    booking_service.get_booking_for_user = AsyncMock(return_value=booking)

    with patch("app.services.booking_service.get_settings") as m:
        m.return_value.cancel_cutoff_minutes = 60
        with pytest.raises(HTTPException) as exc_info:
            await booking_service.cancel_booking("b1", user_id)
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == MSG_CANCEL_TOO_LATE.format(60)


@pytest.mark.asyncio
async def test_cancel_booking_success(
    booking_service,
    mock_session,
    user_id,
):
    later = datetime.now(timezone.utc) + timedelta(hours=2)
    booking = Booking(
        id="b1",
        user_id=user_id,
        table_id="t1",
        booking_date=later.date(),
        start_time=later.time(),
        status=BookingStatus.ACTIVE,
    )
    booking_service.get_booking_for_user = AsyncMock(return_value=booking)

    with patch("app.services.booking_service.get_settings") as m:
        m.return_value.cancel_cutoff_minutes = 60
        await booking_service.cancel_booking("b1", user_id)

    assert booking.status == BookingStatus.CANCELLED
    mock_session.flush.assert_called()
