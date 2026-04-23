import asyncio
import json
import logging
import time
from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING, Any

from core.models import MarketTick

if TYPE_CHECKING:
    from config.settings import Settings

logger = logging.getLogger(__name__)


class BinanceTradeStream:
    def __init__(self, settings: Any):
        self.settings = settings

    def _stream_url(self) -> str:
        streams = "/".join(f"{symbol}@trade" for symbol in self.settings.parsed_binance_symbols)
        base = self.settings.binance_ws_url.rstrip("/")
        if base.endswith("/ws"):
            return f"{base}/{streams}"
        return f"{base}/stream?streams={streams}"

    async def listen_trades(self) -> AsyncGenerator[MarketTick, None]:
        url = self._stream_url()

        while True:
            try:
                logger.info("Connecting Binance WS: %s", url)
                import websockets

                async with websockets.connect(
                    url,
                    ping_interval=20,
                    ping_timeout=20,
                    max_queue=10000,
                    close_timeout=2,
                ) as ws:
                    async for msg in ws:
                        recv_ts_ms = int(time.time() * 1000)
                        payload = json.loads(msg)
                        data = payload.get("data", payload)

                        symbol = str(data.get("s", "")).lower()
                        price = float(data.get("p", 0.0))
                        qty = float(data.get("q", 0.0))
                        ts = int(data.get("T", 0))

                        if symbol and price > 0 and ts > 0:
                            yield MarketTick(
                                symbol=symbol,
                                price=price,
                                quantity=qty,
                                event_ts_ms=ts,
                                recv_ts_ms=recv_ts_ms,
                            )
            except Exception as exc:
                logger.exception("Binance stream error: %s", exc)
                await asyncio.sleep(1.0)
