import logging
import uuid
from typing import TYPE_CHECKING, Any

from core.contract_selector import SelectedTrade
from core.models import ExecutionReport, PositionDecision
from data.polymarket_markets import synthetic_quote
from data.polymarket_orderbook import OrderBookNormalizer, OrderBookSnapshot
from execution.paper_exchange import PaperExchangeSimulator
from execution.polymarket_client import PolymarketClientAdapter, PolymarketOrderRequest

if TYPE_CHECKING:
    from config.settings import Settings

logger = logging.getLogger(__name__)


class ExecutionEngine:
    def __init__(self, settings: Any):
        self.settings = settings
        self.polymarket = PolymarketClientAdapter(settings)
        self.paper_exchange = PaperExchangeSimulator()

    async def _paper_book(self, selected: SelectedTrade) -> OrderBookSnapshot:
        payload = await self.polymarket.fetch_orderbook(selected.token_id)
        parsed = OrderBookNormalizer.from_payload(selected.token_id, payload)
        if parsed:
            return parsed

        # fallback synthetic book around intended limit
        quote = synthetic_quote(selected.limit_price)
        return OrderBookSnapshot(
            token_id=selected.token_id,
            best_bid=quote["bid"],
            best_ask=quote["ask"],
            bid_size=500.0,
            ask_size=500.0,
        )

    async def execute(self, decision: PositionDecision, selected: SelectedTrade | None = None) -> ExecutionReport:
        if self.settings.paper_trading:
            order_id = f"paper-{uuid.uuid4().hex[:12]}"
            if selected is None:
                return ExecutionReport(False, True, order_id, "paper execution missing selected trade")

            book = await self._paper_book(selected)
            sim = self.paper_exchange.simulate_limit(
                side=decision.side,
                limit_price=selected.limit_price,
                size_usdc=decision.size_usdc,
                book=book,
            )
            logger.info(
                "[PAPER] %s %s %.2f USDC @ %.4f | filled=%s reason=%s",
                decision.side.value,
                decision.symbol,
                decision.size_usdc,
                selected.limit_price,
                sim.filled,
                sim.reason,
            )
            return ExecutionReport(
                accepted=sim.filled,
                paper=True,
                order_id=order_id,
                message=sim.reason,
                metadata={
                    "symbol": decision.symbol,
                    "size_usdc": decision.size_usdc,
                    "token_id": selected.token_id,
                    "limit_price": selected.limit_price,
                    "fill_price": sim.fill_price,
                    "filled_size": sim.filled_size,
                    "slippage_bps": sim.slippage_bps,
                },
            )

        if selected is None:
            return ExecutionReport(False, False, None, "missing selected contract")

        if not self.polymarket.is_configured():
            logger.error("Live mode requires Polymarket credentials")
            return ExecutionReport(False, False, None, "missing polymarket credentials")

        req = PolymarketOrderRequest(
            token_id=selected.token_id,
            side=decision.side.value,
            price=selected.limit_price,
            size=decision.size_usdc,
        )
        placed = await self.polymarket.place_limit_order(req)
        if placed.get("status") != "placed":
            return ExecutionReport(False, False, None, f"live placement failed: {placed.get('status')}")

        return ExecutionReport(True, False, placed.get("order_id"), "live order placed", metadata=placed)
