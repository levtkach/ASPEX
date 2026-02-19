from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_session
from app.core.messages import MSG_BOOKING_NOT_FOUND_AFTER_CREATE
from app.models import User
from app.schemas.booking_schema import BookingCreate, BookingResponse, BookingUpdate
from app.services.booking_service import BookingService
from app.tasks.booking_tasks import notify_booking_created

router = APIRouter(prefix="/bookings", tags=["bookings"])


def get_booking_service(session: AsyncSession = Depends(get_session)):
    return BookingService(session)


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    body: BookingCreate,
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    booking = await service.create_booking(current_user.id, body)
    booking = await service.get_booking_for_user(booking.id, current_user.id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=MSG_BOOKING_NOT_FOUND_AFTER_CREATE,
        )
    table_name = booking.table.name if booking.table else ""
    notify_booking_created.delay(booking.id, current_user.email, table_name)
    return BookingResponse.from_booking(booking)


@router.get("/my", response_model=list[BookingResponse])
async def list_my_bookings(
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    bookings = await service.list_my_bookings(current_user.id)
    return [BookingResponse.from_booking(bk) for bk in bookings]


@router.patch("/{booking_id}", response_model=BookingResponse)
async def update_booking(
    booking_id: str,
    body: BookingUpdate,
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    booking = await service.update_booking(booking_id, current_user.id, body)
    return BookingResponse.from_booking(booking)


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_booking(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    await service.cancel_booking(booking_id, current_user.id)
