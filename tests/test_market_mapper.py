from datetime import datetime, timedelta, timezone

from data.polymarket_markets import PolymarketMarketMapper


def test_market_mapper_filters_short_duration_contracts() -> None:
    mapper = PolymarketMarketMapper(min_minutes=5, max_minutes=15)
    end = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()

    markets = [
        {
            "question": "Will BTC be above 100000 at 10:30?",
            "market_slug": "btc-above-100000-1030",
            "end_date_iso": end,
            "outcomes": ["Yes", "No"],
            "clobTokenIds": ["yes1", "no1"],
        }
    ]

    parsed = mapper.parse_markets(markets)
    assert len(parsed) == 1
    assert parsed[0].symbol == "btcusdt"
    assert parsed[0].token_id_yes == "yes1"


def test_market_mapper_select_contract_by_symbol_hint() -> None:
    mapper = PolymarketMarketMapper(min_minutes=5, max_minutes=15)
    end = (datetime.now(timezone.utc) + timedelta(minutes=8)).isoformat()
    contracts = mapper.parse_markets(
        [
            {
                "question": "Will ETH be above 3500 by 11:00?",
                "market_slug": "eth-above-3500",
                "end_date_iso": end,
                "outcomes": ["Yes", "No"],
                "clobTokenIds": ["y2", "n2"],
            }
        ]
    )
    picked = mapper.select_contract("ethusdt", contracts)
    assert picked is not None
    assert picked.symbol == "ethusdt"
