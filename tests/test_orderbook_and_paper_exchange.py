from core.models import Side
from data.polymarket_orderbook import OrderBookNormalizer
from execution.paper_exchange import PaperExchangeSimulator


def test_orderbook_normalizer_parses_dict_levels() -> None:
    payload = {
        "bids": [{"price": 0.48, "size": 120}],
        "asks": [{"price": 0.52, "size": 100}],
    }
    snap = OrderBookNormalizer.from_payload("tok1", payload)

    assert snap is not None
    assert snap.best_bid == 0.48
    assert snap.best_ask == 0.52


def test_paper_exchange_crossing_limit_fills() -> None:
    payload = {
        "bids": [{"price": 0.48, "size": 120}],
        "asks": [{"price": 0.52, "size": 100}],
    }
    snap = OrderBookNormalizer.from_payload("tok1", payload)
    assert snap is not None

    sim = PaperExchangeSimulator(max_slippage_bps=20)
    fill = sim.simulate_limit(Side.BUY, limit_price=0.53, size_usdc=50, book=snap)

    assert fill.filled is True
    assert fill.fill_price >= 0.52
    assert fill.slippage_bps > 0
