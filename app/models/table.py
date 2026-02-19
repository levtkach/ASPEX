from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, gen_uuid


class RestaurantTable(Base, TimestampMixin):
    __tablename__ = "tables"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    bookings: Mapped[list["Booking"]] = relationship(
        "Booking",
        back_populates="table",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"Table {self.name!r} id={self.id}"
