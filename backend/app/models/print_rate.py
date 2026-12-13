from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.enums import ColorMode, PrintSide


class PrintRate(Base):
    """Configurable per-page printing rate by paper size, color mode, and sides."""

    __tablename__ = "print_rates"
    __table_args__ = (
        UniqueConstraint(
            "paper_size",
            "color_mode",
            "print_side",
            name="uq_print_rate_spec",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    paper_size: Mapped[str] = mapped_column(String(20), nullable=False)
    color_mode: Mapped[ColorMode] = mapped_column(Enum(ColorMode), nullable=False)
    print_side: Mapped[PrintSide] = mapped_column(Enum(PrintSide), nullable=False)
    price_per_page: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<PrintRate {self.paper_size} {self.color_mode.value} "
            f"{self.print_side.value}={self.price_per_page}>"
        )
