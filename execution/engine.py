import logging
import uuid
from typing import TYPE_CHECKING, Any

from core.contract_selector import SelectedTrade
from core.models import ExecutionReport, PositionDecision
from execution.polymarket_client import PolymarketClientAdapter, PolymarketOrderRequest

if TYPE_CHECKING:
    from config.settings import Settings

logger = logging.getLogger(__name__)


class ExecutionEngine:
    def __init__(self, settings: Any):
        self.settings = settings
        self.polymarket = PolymarketClientAdapter(settings)

    async def execute(self, decision: PositionDecision, selected: SelectedTrade | None = None) -> ExecutionReport:
        if self.settings.paper_trading:
            order_id = f"paper-{uuid.uuid4().hex[:12]}"
            logger.info(
                "[PAPER] %s %s %.2f USDC @ %s | %s",
                decision.side.value,
                decision.symbol,
                decision.size_usdc,
                selected.limit_price if selected else "n/a",
                decision.reason,
            )
            return ExecutionReport(
                accepted=True,
                paper=True,
                order_id=order_id,
                message="paper fill",
                metadata={
                    "symbol": decision.symbol,
                    "size_usdc": decision.size_usdc,
                    "limit_price": selected.limit_price if selected else None,
                    "token_id": selected.token_id if selected else None,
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
