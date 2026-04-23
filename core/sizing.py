from core.models import EdgeSignal, PositionDecision, Side


class KellySizer:
    """Fractional Kelly sizing under capped single-trade exposure."""

    def __init__(self, bankroll_usdc: float, max_position_pct: float = 0.03, kelly_fraction: float = 0.5):
        self.bankroll_usdc = bankroll_usdc
        self.max_position_pct = max_position_pct
        self.kelly_fraction = kelly_fraction

    def size_position(self, signal: EdgeSignal) -> PositionDecision | None:
        side = Side.BUY if signal.implied_prob_shift > 0 else Side.SELL
        p = min(max(0.50 + signal.implied_prob_shift, 0.01), 0.99)

        b = 1.0
        q = 1 - p
        raw_kelly = ((b * p) - q) / b
        scaled_kelly = max(raw_kelly, 0.0) * self.kelly_fraction * signal.confidence

        if scaled_kelly <= 0:
            return None

        max_alloc = self.bankroll_usdc * self.max_position_pct
        size_usdc = min(self.bankroll_usdc * scaled_kelly, max_alloc)
        if size_usdc <= 0:
            return None

        return PositionDecision(
            symbol=signal.symbol,
            side=side,
            size_usdc=round(size_usdc, 2),
            edge=signal.implied_prob_shift,
            confidence=signal.confidence,
            reason=(
                f"kelly={scaled_kelly:.4f}, move_bps={signal.price_move_bps:.2f}, "
                f"latency_ms={signal.latency_ms}"
            ),
        )
