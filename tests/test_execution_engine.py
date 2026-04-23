import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

from core.contract_selector import SelectedTrade
from core.models import PositionDecision, Side
from data.polymarket_markets import PolymarketContract
from execution.engine import ExecutionEngine


def test_execution_engine_paper_returns_order_id() -> None:
    settings = SimpleNamespace(
        paper_trading=True,
        polymarket_private_key="",
        polymarket_host="https://clob.polymarket.com",
        polymarket_chain_id=137,
        polymarket_signature_type=1,
        polymarket_funder="",
    )
    engine = ExecutionEngine(settings)
    decision = PositionDecision("btcusdt", Side.BUY, 50.0, 0.02, 0.7, "test")
    contract = PolymarketContract(
        market_slug="btc-1",
        question="Will BTC be above 100k",
        symbol="btcusdt",
        token_id_yes="y1",
        token_id_no="n1",
        end_time=datetime.now(timezone.utc),
    )
    selected = SelectedTrade(contract=contract, token_id="y1", limit_price=0.99, expected_edge=0.02)

    report = asyncio.run(engine.execute(decision, selected))

    assert report.paper is True
    assert report.order_id is not None
    assert report.metadata["slippage_bps"] >= 0
