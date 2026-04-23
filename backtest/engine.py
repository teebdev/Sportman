from dataclasses import dataclass
from statistics import mean

from core.models import EdgeSignal, PositionDecision, Side
from core.sizing import KellySizer


@dataclass(slots=True)
class BacktestTrade:
    side: Side
    entry_prob: float
    exit_prob: float
    size_usdc: float
    pnl: float
    slippage_bps: float
    latency_ms: int


class BacktestEngine:
    """Event-style replay with basic lifecycle and KPI reporting."""

    def __init__(self, sizer: KellySizer, assumed_slippage_bps: float = 8.0):
        self.sizer = sizer
        self.assumed_slippage_bps = assumed_slippage_bps

    def run(self, signals: list[EdgeSignal]) -> dict:
        open_trade: tuple[PositionDecision, EdgeSignal] | None = None
        trades: list[BacktestTrade] = []

        for signal in signals:
            decision = self.sizer.size_position(signal)
            if not decision:
                continue

            if open_trade is None:
                open_trade = (decision, signal)
                continue

            prev_decision, prev_signal = open_trade
            if prev_decision.side == decision.side:
                continue

            trades.append(self._close_trade(prev_decision, prev_signal, signal))
            open_trade = (decision, signal)

        if open_trade is not None:
            # Flat close last trade at neutral probability for conservative accounting.
            prev_decision, prev_signal = open_trade
            terminal = EdgeSignal(
                symbol=prev_signal.symbol,
                ref_price=prev_signal.ref_price,
                price_move_bps=0,
                implied_prob_shift=0,
                confidence=prev_signal.confidence,
                generated_ts_ms=prev_signal.generated_ts_ms,
                latency_ms=prev_signal.latency_ms,
            )
            trades.append(self._close_trade(prev_decision, prev_signal, terminal))

        return self._kpis(trades)

    def _close_trade(self, decision: PositionDecision, entry: EdgeSignal, exit_sig: EdgeSignal) -> BacktestTrade:
        entry_prob = min(max(0.5 + entry.implied_prob_shift, 0.01), 0.99)
        exit_prob = min(max(0.5 + exit_sig.implied_prob_shift, 0.01), 0.99)

        pnl_raw = (exit_prob - entry_prob) * decision.size_usdc
        if decision.side == Side.SELL:
            pnl_raw *= -1

        fee_drag = (self.assumed_slippage_bps / 10_000) * decision.size_usdc
        pnl = pnl_raw - fee_drag

        return BacktestTrade(
            side=decision.side,
            entry_prob=entry_prob,
            exit_prob=exit_prob,
            size_usdc=decision.size_usdc,
            pnl=round(pnl, 6),
            slippage_bps=self.assumed_slippage_bps,
            latency_ms=entry.latency_ms,
        )

    def _kpis(self, trades: list[BacktestTrade]) -> dict:
        if not trades:
            return {
                "trades": 0,
                "win_rate": 0.0,
                "expectancy": 0.0,
                "net_pnl": 0.0,
                "avg_slippage_bps": 0.0,
                "avg_latency_ms": 0.0,
                "max_drawdown": 0.0,
            }

        pnls = [t.pnl for t in trades]
        wins = [p for p in pnls if p > 0]

        equity = 0.0
        peak = 0.0
        max_dd = 0.0
        for pnl in pnls:
            equity += pnl
            peak = max(peak, equity)
            max_dd = min(max_dd, equity - peak)

        return {
            "trades": len(trades),
            "win_rate": round(len(wins) / len(trades), 4),
            "expectancy": round(mean(pnls), 6),
            "net_pnl": round(sum(pnls), 6),
            "avg_slippage_bps": round(mean(t.slippage_bps for t in trades), 4),
            "avg_latency_ms": round(mean(t.latency_ms for t in trades), 2),
            "max_drawdown": round(abs(max_dd), 6),
        }
