import enum


class ColorMode(str, enum.Enum):
    """Print color options."""

    BW = "bw"
    COLOR = "color"


class PrintSide(str, enum.Enum):
    """Single-sided vs double-sided printing."""

    SINGLE = "single"
    DOUBLE = "double"


class OrderStatus(str, enum.Enum):
    """Lifecycle states of a print order."""

    PENDING_CONFIRMATION = "pending_confirmation"
    QUEUED = "queued"
    PRINTING = "printing"
    READY = "ready"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NEEDS_ATTENTION = "needs_attention"


class PrinterStatus(str, enum.Enum):
    """Operational state of a shop printer."""

    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"
    MAINTENANCE = "maintenance"
