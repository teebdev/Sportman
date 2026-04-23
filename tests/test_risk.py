from core.models import PositionDecision, Side
from core.risk import RiskManager, RiskState


def test_risk_blocks_on_consecutive_losses() -> None:
    risk = RiskManager(max_drawdown_pct=0.1, max_consecutive_losses=3)
    state = RiskState(starting_equity=1000, current_equity=980, consecutive_losses=3)
    decision = PositionDecision(symbol="btcusdt", side=Side.BUY, size_usdc=20, edge=0.1, confidence=0.5, reason="test")

    approved, reason = risk.check(state, decision)
    assert not approved
    assert "consecutive losses" in reason
