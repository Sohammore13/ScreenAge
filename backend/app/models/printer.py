from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, DateTime, Enum, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import PrinterStatus

if TYPE_CHECKING:
    from app.models.order import Order


class Printer(Base):
    """Represents a physical printer available in the print shop."""

    __tablename__ = "printers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    model_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    supports_color: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    supports_duplex: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    supported_paper_sizes: Mapped[List[str]] = mapped_column(
        JSON, default=lambda: ["A4"], nullable=False
    )

    status: Mapped[PrinterStatus] = mapped_column(
        Enum(PrinterStatus), default=PrinterStatus.IDLE, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    orders: Mapped[List["Order"]] = relationship("Order", back_populates="printer")

    def __repr__(self) -> str:
        return f"<Printer id={self.id} name={self.name!r} status={self.status.value}>"
