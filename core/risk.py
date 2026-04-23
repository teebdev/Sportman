from dataclasses import dataclass

from core.models import PositionDecision


@dataclass
class RiskState:
    starting_equity: float
    current_equity: float
    daily_pnl: float = 0.0
    consecutive_losses: int = 0


class RiskManager:
    def __init__(self, max_drawdown_pct: float, max_consecutive_losses: int):
        self.max_drawdown_pct = max_drawdown_pct
        self.max_consecutive_losses = max_consecutive_losses

    def check(self, state: RiskState, decision: PositionDecision) -> tuple[bool, str]:
        if state.starting_equity <= 0:
            return False, "Invalid equity baseline"

        drawdown = (state.starting_equity - state.current_equity) / state.starting_equity
        if drawdown >= self.max_drawdown_pct:
            return False, f"Circuit breaker: drawdown {drawdown:.2%} exceeds limit"

        if state.consecutive_losses >= self.max_consecutive_losses:
            return False, "Circuit breaker: max consecutive losses reached"

        if decision.size_usdc <= 0:
            return False, "Non-positive position size"

        return True, "approved"
