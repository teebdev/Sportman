from collections.abc import Iterable

from core.models import EdgeSignal
from core.sizing import KellySizer


class BacktestEngine:
    """Minimal historical replay for EdgeSignal streams."""

    def __init__(self, sizer: KellySizer):
        self.sizer = sizer

    def run(self, signals: Iterable[EdgeSignal]) -> dict:
        trades = 0
        exposure = 0.0
        for sig in signals:
            decision = self.sizer.size_position(sig)
            if not decision:
                continue
            trades += 1
            exposure += decision.size_usdc

        return {
            "trades": trades,
            "gross_exposure": round(exposure, 2),
            "avg_size_usdc": round(exposure / trades, 2) if trades else 0.0,
        }
