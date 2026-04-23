from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class OrderBookSnapshot:
    token_id: str
    best_bid: float
    best_ask: float
    bid_size: float
    ask_size: float


class OrderBookNormalizer:
    """Normalize diverse Polymarket order book payloads to a compact snapshot."""

    @staticmethod
    def from_payload(token_id: str, payload: dict) -> OrderBookSnapshot | None:
        bids = payload.get("bids") or payload.get("buy") or []
        asks = payload.get("asks") or payload.get("sell") or []

        best_bid_price, best_bid_size = OrderBookNormalizer._best_level(bids, highest=True)
        best_ask_price, best_ask_size = OrderBookNormalizer._best_level(asks, highest=False)

        if best_bid_price <= 0 or best_ask_price <= 0 or best_ask_price <= best_bid_price:
            return None

        return OrderBookSnapshot(
            token_id=token_id,
            best_bid=best_bid_price,
            best_ask=best_ask_price,
            bid_size=best_bid_size,
            ask_size=best_ask_size,
        )

    @staticmethod
    def _best_level(levels: list, highest: bool) -> tuple[float, float]:
        parsed: list[tuple[float, float]] = []
        for lvl in levels:
            if isinstance(lvl, dict):
                price = float(lvl.get("price", lvl.get("p", 0.0)) or 0.0)
                size = float(lvl.get("size", lvl.get("s", 0.0)) or 0.0)
            elif isinstance(lvl, (list, tuple)) and len(lvl) >= 2:
                price = float(lvl[0] or 0.0)
                size = float(lvl[1] or 0.0)
            else:
                continue
            if price > 0 and size >= 0:
                parsed.append((price, size))

        if not parsed:
            return 0.0, 0.0

        parsed.sort(key=lambda x: x[0], reverse=highest)
        return parsed[0]
