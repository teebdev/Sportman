from backtest.engine import BacktestEngine
from core.models import EdgeSignal
from core.sizing import KellySizer


def test_backtest_engine_generates_kpis() -> None:
    sizer = KellySizer(bankroll_usdc=5000, max_position_pct=0.05, kelly_fraction=0.7)
    engine = BacktestEngine(sizer=sizer, assumed_slippage_bps=8)

    signals = [
        EdgeSignal("btcusdt", 100000, 30, 0.03, 0.8, 1, 80),
        EdgeSignal("btcusdt", 100100, -35, -0.04, 0.8, 2, 90),
        EdgeSignal("btcusdt", 100090, 28, 0.02, 0.7, 3, 70),
    ]

    report = engine.run(signals)

    assert report["trades"] >= 1
    assert "expectancy" in report
    assert "max_drawdown" in report
