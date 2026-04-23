from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass(slots=True)
class MarketTick:
    symbol: str
    price: float
    quantity: float
    event_ts_ms: int
    recv_ts_ms: int

    @property
    def event_time(self) -> datetime:
        return datetime.fromtimestamp(self.event_ts_ms / 1000, tz=timezone.utc)

    @property
    def latency_ms(self) -> int:
        return max(self.recv_ts_ms - self.event_ts_ms, 0)


@dataclass(slots=True)
class EdgeSignal:
    symbol: str
    ref_price: float
    price_move_bps: float
    implied_prob_shift: float
    confidence: float
    generated_ts_ms: int
    latency_ms: int


@dataclass(slots=True)
class PositionDecision:
    symbol: str
    side: Side
    size_usdc: float
    edge: float
    confidence: float
    reason: str


@dataclass(slots=True)
class ExecutionReport:
    accepted: bool
    paper: bool
    order_id: str | None
    message: str
    metadata: dict = field(default_factory=dict)
