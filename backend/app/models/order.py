from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import ColorMode, OrderStatus, PrintSide

if TYPE_CHECKING:
    from app.models.customer import Customer
    from app.models.printer import Printer


class Order(Base):
    """Represents a customer print job and its queue/printer assignment."""

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    token_number: Mapped[str] = mapped_column(
        String(20), unique=True, index=True, nullable=False
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), index=True, nullable=False
    )
    printer_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("printers.id"), index=True, nullable=True
    )

    # Document metadata
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(String(20), nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Print specifications
    copies: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    color_mode: Mapped[ColorMode] = mapped_column(
        Enum(ColorMode), default=ColorMode.BW, nullable=False
    )
    print_side: Mapped[PrintSide] = mapped_column(
        Enum(PrintSide), default=PrintSide.SINGLE, nullable=False
    )
    paper_size: Mapped[str] = mapped_column(String(20), default="A4", nullable=False)

    # Pricing and confirmation
    total_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    price_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Queue and operational tracking
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus), default=OrderStatus.PENDING_CONFIRMATION, nullable=False
    )
    queue_position: Mapped[Optional[int]] = mapped_column(
        Integer, index=True, nullable=True
    )
    requires_manual_attention: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    attention_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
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

    customer: Mapped["Customer"] = relationship("Customer", back_populates="orders")
    printer: Mapped[Optional["Printer"]] = relationship(
        "Printer", back_populates="orders"
    )

    def __repr__(self) -> str:
        return (
            f"<Order id={self.id} token={self.token_number!r} "
            f"status={self.status.value}>"
        )
