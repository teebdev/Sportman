from collections import defaultdict, deque
from typing import Deque

from core.models import EdgeSignal, MarketTick


class ProbabilityShiftCalculator:
    """Convert Binance microstructure moves into binary probability shifts."""

    def __init__(
        self,
        lookback_ticks: int = 120,
        scale_factor: float = 0.60,
        min_edge_bps: float = 12.0,
        max_signal_latency_ms: int = 3_000,
    ):
        self.lookback_ticks = lookback_ticks
        self.scale_factor = scale_factor
        self.min_edge_bps = min_edge_bps
        self.max_signal_latency_ms = max_signal_latency_ms
        self._history: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=self.lookback_ticks))

    def on_tick(self, tick: MarketTick) -> EdgeSignal | None:
        if tick.latency_ms > self.max_signal_latency_ms:
            return None

        series = self._history[tick.symbol]
        anchor = series[0] if len(series) > 4 else tick.price
        previous = series[-1] if series else tick.price
        series.append(tick.price)

        if previous <= 0 or anchor <= 0:
            return None

        move_bps = ((tick.price - previous) / previous) * 10_000
        drift_bps = ((tick.price - anchor) / anchor) * 10_000
        weighted_bps = (0.65 * move_bps) + (0.35 * drift_bps)

        if abs(weighted_bps) < self.min_edge_bps:
            return None

        implied_prob_shift = max(min((weighted_bps * self.scale_factor) / 10_000, 0.40), -0.40)
        confidence = min(abs(weighted_bps) / 65, 1.0)

        return EdgeSignal(
            symbol=tick.symbol,
            ref_price=tick.price,
            price_move_bps=weighted_bps,
            implied_prob_shift=implied_prob_shift,
            confidence=confidence,
            generated_ts_ms=tick.recv_ts_ms,
            latency_ms=tick.latency_ms,
        )
