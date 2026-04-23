from __future__ import annotations

from dataclasses import dataclass

from core.models import Side
from data.polymarket_orderbook import OrderBookSnapshot


@dataclass(slots=True)
class SimulatedFill:
    filled: bool
    fill_price: float
    filled_size: float
    slippage_bps: float
    reason: str


class PaperExchangeSimulator:
    """Simple queue/slippage-aware fill simulator for paper trading."""

    def __init__(self, max_slippage_bps: float = 20.0):
        self.max_slippage_bps = max_slippage_bps

    def simulate_limit(
        self,
        side: Side,
        limit_price: float,
        size_usdc: float,
        book: OrderBookSnapshot,
    ) -> SimulatedFill:
        if side == Side.BUY:
            crossing = limit_price >= book.best_ask
            top_price = book.best_ask
            top_size = book.ask_size
        else:
            crossing = limit_price <= book.best_bid
            top_price = book.best_bid
            top_size = book.bid_size

        if not crossing:
            return SimulatedFill(False, 0.0, 0.0, 0.0, "resting order")

        fill_ratio = 1.0 if top_size <= 0 else min(size_usdc / max(top_size, 1e-9), 1.0)
        filled_size = round(size_usdc * fill_ratio, 4)

        # Slippage grows as requested size consumes liquidity.
        slip_bps = min(self.max_slippage_bps * fill_ratio, self.max_slippage_bps)
        if side == Side.BUY:
            fill_price = min(top_price * (1 + slip_bps / 10_000), 0.999)
        else:
            fill_price = max(top_price * (1 - slip_bps / 10_000), 0.001)

        return SimulatedFill(True, round(fill_price, 4), filled_size, round(slip_bps, 4), "crossed top-of-book")
