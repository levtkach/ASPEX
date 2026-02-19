from app.core.config import get_settings


def test_settings_load_from_env():
    settings = get_settings()
    assert settings.app_name == "Restaurant Booking API"
    assert settings.jwt_algorithm == "HS256"
    assert settings.restaurant_open_hour == 12
    assert settings.restaurant_close_hour == 22
    assert settings.booking_slot_minutes == 120


def test_settings_close_after_open():
    settings = get_settings()
    assert settings.restaurant_close_hour > settings.restaurant_open_hour
