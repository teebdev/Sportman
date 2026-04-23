from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(slots=True)
class PolymarketContract:
    market_slug: str
    question: str
    symbol: str
    token_id_yes: str
    token_id_no: str
    end_time: datetime

    @property
    def minutes_to_expiry(self) -> float:
        now = datetime.now(timezone.utc)
        return (self.end_time - now).total_seconds() / 60


class PolymarketMarketMapper:
    """Maps active Polymarket BTC/ETH short-duration contracts for fast selection."""

    SYMBOL_HINTS = {
        "btcusdt": ["btc", "bitcoin"],
        "ethusdt": ["eth", "ethereum"],
    }

    def __init__(self, min_minutes: int = 5, max_minutes: int = 15):
        self.min_minutes = min_minutes
        self.max_minutes = max_minutes

    def parse_markets(self, markets: list[dict]) -> list[PolymarketContract]:
        parsed: list[PolymarketContract] = []
        for market in markets:
            contract = self._parse_market(market)
            if contract is None:
                continue
            mins = contract.minutes_to_expiry
            if self.min_minutes <= mins <= self.max_minutes:
                parsed.append(contract)
        return parsed

    def select_contract(self, symbol: str, contracts: list[PolymarketContract]) -> PolymarketContract | None:
        hints = self.SYMBOL_HINTS.get(symbol.lower(), [symbol.lower()])
        candidates = [
            c
            for c in contracts
            if any(hint in c.question.lower() or hint in c.market_slug.lower() for hint in hints)
        ]
        if not candidates:
            return None
        candidates.sort(key=lambda c: abs(c.minutes_to_expiry - self.min_minutes))
        return candidates[0]

    def _parse_market(self, market: dict) -> PolymarketContract | None:
        question = str(market.get("question", "")).strip()
        slug = str(market.get("market_slug", market.get("slug", ""))).strip()
        end_raw = market.get("end_date_iso") or market.get("endDate") or market.get("end_time")
        outcomes = market.get("outcomes", [])
        clob_ids = market.get("clobTokenIds", market.get("clob_token_ids", []))

        if not question or not slug or not end_raw:
            return None

        if isinstance(clob_ids, str):
            clob_ids = [x.strip() for x in clob_ids.split(",") if x.strip()]
        if len(clob_ids) < 2:
            return None

        end_time = self._parse_time(end_raw)
        if end_time is None:
            return None

        symbol = self._infer_symbol(question + " " + slug)
        if symbol is None:
            return None

        token_yes, token_no = self._resolve_tokens(outcomes, clob_ids)
        return PolymarketContract(
            market_slug=slug,
            question=question,
            symbol=symbol,
            token_id_yes=token_yes,
            token_id_no=token_no,
            end_time=end_time,
        )

    @staticmethod
    def _parse_time(raw: str) -> datetime | None:
        try:
            raw = raw.replace("Z", "+00:00")
            dt = datetime.fromisoformat(raw)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except ValueError:
            return None

    def _infer_symbol(self, text: str) -> str | None:
        lower = text.lower()
        if re.search(r"\bbtc\b|bitcoin", lower):
            return "btcusdt"
        if re.search(r"\beth\b|ethereum", lower):
            return "ethusdt"
        return None

    @staticmethod
    def _resolve_tokens(outcomes: list, clob_ids: list[str]) -> tuple[str, str]:
        if outcomes and len(outcomes) >= 2:
            first = str(outcomes[0]).lower()
            if first == "yes":
                return clob_ids[0], clob_ids[1]
            if first == "no":
                return clob_ids[1], clob_ids[0]

        # Fallback assumption used by many markets: [YES, NO]
        return clob_ids[0], clob_ids[1]


def synthetic_quote(prob: float, spread_bps: float = 80) -> dict[str, float]:
    """Generate bid/ask odds for paper simulation when live book data is absent."""
    prob = min(max(prob, 0.02), 0.98)
    half_spread = (spread_bps / 10_000) / 2
    bid = max(prob - half_spread, 0.01)
    ask = min(prob + half_spread, 0.99)
    return {"bid": bid, "ask": ask}
