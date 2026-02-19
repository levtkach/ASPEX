import logging

from app.core.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.booking_tasks.notify_booking_created")
def notify_booking_created(booking_id: str, user_email: str, table_name: str):
    logger.info(
        "Booking created: booking_id=%s user_email=%s table=%s",
        booking_id,
        user_email,
        table_name,
    )
