from datetime import datetime, timedelta, timezone

from core.contract_selector import ContractSelector
from core.models import EdgeSignal, PositionDecision, Side
from data.polymarket_markets import PolymarketContract, PolymarketMarketMapper


def test_contract_selector_returns_yes_token_for_positive_edge() -> None:
    mapper = PolymarketMarketMapper(min_minutes=5, max_minutes=15)
    selector = ContractSelector(mapper)

    contract = PolymarketContract(
        market_slug="btc-test",
        question="Will BTC be above 100000?",
        symbol="btcusdt",
        token_id_yes="yes-token",
        token_id_no="no-token",
        end_time=datetime.now(timezone.utc) + timedelta(minutes=9),
    )
    signal = EdgeSignal(
        symbol="btcusdt",
        ref_price=100000,
        price_move_bps=25,
        implied_prob_shift=0.02,
        confidence=0.8,
        generated_ts_ms=1,
        latency_ms=50,
    )
    decision = PositionDecision("btcusdt", Side.BUY, 100, 0.02, 0.8, "test")

    selected = selector.choose(signal, decision, [contract])
    assert selected is not None
    assert selected.token_id == "yes-token"
