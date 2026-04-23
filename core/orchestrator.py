import asyncio
import logging
import time

from agents.debate import DebateCoordinator
from config.settings import Settings
from core.contract_selector import ContractSelector
from core.probability import ProbabilityShiftCalculator
from core.risk import RiskManager, RiskState
from core.sizing import KellySizer
from data.binance_ws import BinanceTradeStream
from data.polymarket_markets import PolymarketContract, PolymarketMarketMapper
from execution.engine import ExecutionEngine

logger = logging.getLogger(__name__)


class TradingOrchestrator:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.stream = BinanceTradeStream(settings)
        self.prob_calc = ProbabilityShiftCalculator(
            min_edge_bps=settings.min_edge_bps,
            max_signal_latency_ms=settings.max_signal_latency_ms,
        )
        self.sizer = KellySizer(
            bankroll_usdc=settings.portfolio_usdc,
            max_position_pct=settings.max_position_pct,
            kelly_fraction=settings.kelly_fraction,
        )
        self.risk = RiskManager(
            max_drawdown_pct=settings.max_daily_drawdown_pct,
            max_consecutive_losses=settings.max_consecutive_losses,
        )
        self.execution = ExecutionEngine(settings=settings)
        self.debate = DebateCoordinator()
        self.market_mapper = PolymarketMarketMapper(min_minutes=5, max_minutes=15)
        self.selector = ContractSelector(self.market_mapper)
        self.contracts: list[PolymarketContract] = []
        self.last_market_refresh = 0.0

        self.risk_state = RiskState(
            starting_equity=settings.portfolio_usdc,
            current_equity=settings.portfolio_usdc,
        )

    async def _refresh_markets_if_needed(self) -> None:
        now = time.time()
        if now - self.last_market_refresh < 30:
            return

        try:
            raw = await self.execution.polymarket.fetch_active_markets(limit=300)
            self.contracts = self.market_mapper.parse_markets(raw)
            self.last_market_refresh = now
            logger.info("Market refresh complete: %d eligible contracts", len(self.contracts))
        except Exception as exc:
            logger.warning("Market refresh failed: %s", exc)

    async def start(self) -> None:
        logger.info("Starting orchestrator (paper_trading=%s)", self.settings.paper_trading)
        await self._refresh_markets_if_needed()

        async for tick in self.stream.listen_trades():
            await self._refresh_markets_if_needed()

            signal = self.prob_calc.on_tick(tick)
            if not signal:
                continue

            consensus = self.debate.evaluate(signal)
            if not consensus.should_trade:
                logger.debug("Debate rejected signal: %s", consensus.reason)
                continue

            decision = self.sizer.size_position(signal)
            if not decision:
                continue

            approved, reason = self.risk.check(self.risk_state, decision)
            if not approved:
                logger.warning("Risk rejected trade: %s", reason)
                continue

            selected = self.selector.choose(signal, decision, self.contracts)
            if selected is None:
                logger.debug("No eligible contract found for %s", signal.symbol)
                continue

            report = await self.execution.execute(decision, selected)
            if not report.accepted:
                logger.warning("Execution rejected: %s", report.message)

            await asyncio.sleep(0)
