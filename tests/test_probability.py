from core.models import MarketTick
from core.probability import ProbabilityShiftCalculator


def test_probability_signal_generated_on_large_move() -> None:
    calc = ProbabilityShiftCalculator(min_edge_bps=1)

    tick1 = MarketTick(symbol="btcusdt", price=100.0, quantity=1.0, event_ts_ms=1_000, recv_ts_ms=1_010)
    tick2 = MarketTick(symbol="btcusdt", price=100.5, quantity=1.0, event_ts_ms=2_000, recv_ts_ms=2_015)

    assert calc.on_tick(tick1) is None
    signal = calc.on_tick(tick2)

    assert signal is not None
    assert signal.symbol == "btcusdt"
    assert signal.implied_prob_shift > 0


def test_probability_rejects_stale_ticks() -> None:
    calc = ProbabilityShiftCalculator(min_edge_bps=1, max_signal_latency_ms=5)

    stale_tick = MarketTick(symbol="ethusdt", price=100.5, quantity=1.0, event_ts_ms=1_000, recv_ts_ms=1_250)

    assert calc.on_tick(stale_tick) is None
