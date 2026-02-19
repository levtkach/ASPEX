import asyncio
import sys

from sqlalchemy import select

from app.core.database import async_session_factory
from app.models import RestaurantTable


def _rows():
    return (
        [(2, f"Table-2-{i}") for i in range(1, 8)]
        + [(3, f"Table-3-{i}") for i in range(1, 7)]
        + [(6, f"Table-6-{i}") for i in range(1, 4)]
    )


async def seed():
    async with async_session_factory() as session:
        result = await session.execute(select(RestaurantTable.id))
        existing = result.scalars().first()
        if existing:
            print("Tables already seeded, skip.", file=sys.stderr)
            return
        for capacity, name in _rows():
            session.add(RestaurantTable(capacity=capacity, name=name))
        await session.commit()
    print("Seeded 16 tables (7×2, 6×3, 3×6).")


if __name__ == "__main__":
    asyncio.run(seed())
