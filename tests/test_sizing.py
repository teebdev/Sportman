from core.models import EdgeSignal
from core.sizing import KellySizer


def test_kelly_sizer_respects_position_cap() -> None:
    sizer = KellySizer(bankroll_usdc=10_000, max_position_pct=0.02, kelly_fraction=1.0)

    signal = EdgeSignal(
        symbol="ethusdt",
        ref_price=3000,
        price_move_bps=35,
        implied_prob_shift=0.20,
        confidence=0.9,
        generated_ts_ms=1,
        latency_ms=100,
    )
    decision = sizer.size_position(signal)

    assert decision is not None
    assert decision.size_usdc <= 200
