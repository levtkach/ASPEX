from datetime import date, time
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from app.core.messages import MSG_INVALID_SLOT_EXAMPLE
from app.models import RestaurantTable
from app.services.table_service import TableService


@pytest.fixture
def mock_session():
    return AsyncMock()


@pytest.fixture
def table_service(mock_session):
    return TableService(mock_session)


def test_valid_slot_times():
    from app.core.restaurant_rules import get_valid_slot_starts, is_valid_slot_start

    slots = get_valid_slot_starts()
    assert time(12, 0, 0) in slots
    assert time(14, 0, 0) in slots
    assert time(20, 0, 0) in slots
    assert time(22, 0, 0) not in slots
    assert is_valid_slot_start(time(14, 0, 0)) is True
    assert is_valid_slot_start(time(13, 0, 0)) is False
    assert is_valid_slot_start(time(21, 0, 0)) is False


@pytest.mark.asyncio
async def test_get_available_tables_invalid_slot_raises_400(table_service):
    with pytest.raises(HTTPException) as exc_info:
        await table_service.get_available_tables(
            date(2026, 3, 15),
            time(13, 30, 0),
        )
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == MSG_INVALID_SLOT_EXAMPLE


@pytest.mark.asyncio
async def test_get_available_tables_returns_only_free_tables(table_service):
    table1 = RestaurantTable(id="t1", capacity=2, name="Table-2-1")
    table2 = RestaurantTable(id="t2", capacity=2, name="Table-2-2")
    table3 = RestaurantTable(id="t3", capacity=3, name="Table-3-1")
    all_tables = [table1, table2, table3]
    booked_ids = {"t2"}

    table_service._repo.get_all_tables = AsyncMock(return_value=all_tables)
    table_service._repo.get_booked_table_ids_for_slot = AsyncMock(return_value=booked_ids)

    result = await table_service.get_available_tables(
        date(2026, 3, 15),
        time(14, 0, 0),
    )

    assert len(result) == 2
    ids = {t.id for t in result}
    assert "t1" in ids
    assert "t3" in ids
    assert "t2" not in ids


@pytest.mark.asyncio
async def test_get_available_tables_all_free(table_service):
    table1 = RestaurantTable(id="t1", capacity=2, name="T1")
    table_service._repo.get_all_tables = AsyncMock(return_value=[table1])
    table_service._repo.get_booked_table_ids_for_slot = AsyncMock(return_value=set())

    result = await table_service.get_available_tables(
        date(2026, 3, 15),
        time(12, 0, 0),
    )

    assert len(result) == 1
    assert result[0].id == "t1"


@pytest.mark.asyncio
async def test_get_available_tables_all_booked(table_service):
    table1 = RestaurantTable(id="t1", capacity=2, name="T1")
    table_service._repo.get_all_tables = AsyncMock(return_value=[table1])
    table_service._repo.get_booked_table_ids_for_slot = AsyncMock(return_value={"t1"})

    result = await table_service.get_available_tables(
        date(2026, 3, 15),
        time(18, 0, 0),
    )

    assert len(result) == 0
