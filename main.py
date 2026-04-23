import asyncio
import logging

from config.settings import get_settings
from core.orchestrator import TradingOrchestrator


async def run() -> None:
    settings = get_settings()

    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    orchestrator = TradingOrchestrator(settings=settings)
    await orchestrator.start()


if __name__ == "__main__":
    asyncio.run(run())
