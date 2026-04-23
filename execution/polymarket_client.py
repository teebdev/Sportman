from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from config.settings import Settings

try:
    from py_clob_client.client import ClobClient
except ImportError:  # pragma: no cover
    ClobClient = None


@dataclass(slots=True)
class PolymarketOrderRequest:
    token_id: str
    side: str
    price: float
    size: float


class PolymarketClientAdapter:
    def __init__(self, settings: Any):
        self.settings = settings
        self._client: ClobClient | None = None

    def is_configured(self) -> bool:
        return bool(getattr(self.settings, "polymarket_private_key", ""))

    def get_client(self) -> ClobClient:
        if ClobClient is None:
            raise RuntimeError("py-clob-client is not installed")
        if not self.is_configured():
            raise RuntimeError("Polymarket credentials are not configured")
        if self._client is None:
            self._client = ClobClient(
                host=self.settings.polymarket_host,
                key=self.settings.polymarket_private_key,
                chain_id=self.settings.polymarket_chain_id,
                signature_type=self.settings.polymarket_signature_type,
                funder=self.settings.polymarket_funder or None,
            )
        return self._client

    async def fetch_active_markets(self, limit: int = 200) -> list[dict]:
        url = f"{self.settings.polymarket_host.rstrip('/')}/markets"
        params = {"closed": "false", "limit": str(limit)}
        try:
            import aiohttp
        except ImportError:
            return []

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=8) as resp:
                if resp.status != 200:
                    return []
                data = await resp.json()
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for key in ("data", "markets", "results"):
                val = data.get(key)
                if isinstance(val, list):
                    return val
        return []

    async def fetch_orderbook(self, token_id: str) -> dict:
        url = f"{self.settings.polymarket_host.rstrip('/')}/book"
        params = {"token_id": token_id}
        try:
            import aiohttp
        except ImportError:
            return {}

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=5) as resp:
                if resp.status != 200:
                    return {}
                data = await resp.json()
        if isinstance(data, dict):
            return data
        return {}

    async def place_limit_order(self, req: PolymarketOrderRequest) -> dict:
        client = self.get_client()
        # Explicitly disabled until next validation phase.
        return {
            "status": "not_implemented",
            "token_id": req.token_id,
            "side": req.side,
            "price": req.price,
            "size": req.size,
            "client_initialized": client is not None,
        }
