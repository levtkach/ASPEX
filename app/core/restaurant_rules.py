from datetime import date, datetime, time

from app.core.config import get_settings


def is_slot_in_past(booking_date: date, start_time: time):
    slot_dt = datetime.combine(booking_date, start_time)
    return slot_dt < datetime.now()


def get_valid_slot_starts():
    s = get_settings()
    slot_minutes = s.booking_slot_minutes
    open_hour = s.restaurant_open_hour
    close_hour = s.restaurant_close_hour
    slots = []
    minute = 0
    while open_hour * 60 + minute + slot_minutes <= close_hour * 60:
        h = open_hour + (minute // 60)
        m = minute % 60
        slots.append(time(h, m, 0))
        minute += slot_minutes
    return slots


def is_valid_slot_start(booking_time: time):
    return booking_time in get_valid_slot_starts()


def get_working_hours():
    s = get_settings()
    return time(s.restaurant_open_hour, 0, 0), time(s.restaurant_close_hour, 0, 0)
