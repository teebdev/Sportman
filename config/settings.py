from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    bot_env: str = Field(default="dev", alias="BOT_ENV")
    paper_trading: bool = Field(default=True, alias="PAPER_TRADING")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    binance_ws_url: str = Field(default="wss://stream.binance.com:9443/ws", alias="BINANCE_WS_URL")
    binance_symbols: str = Field(default="btcusdt,ethusdt", alias="BINANCE_SYMBOLS")

    polymarket_host: str = Field(default="https://clob.polymarket.com", alias="POLYMARKET_HOST")
    polymarket_chain_id: int = Field(default=137, alias="POLYMARKET_CHAIN_ID")
    polymarket_private_key: str = Field(default="", alias="POLYMARKET_PRIVATE_KEY")
    polymarket_proxy_address: str = Field(default="", alias="POLYMARKET_PROXY_ADDRESS")
    polymarket_funder: str = Field(default="", alias="POLYMARKET_FUNDER")
    polymarket_signature_type: int = Field(default=1, alias="POLYMARKET_SIGNATURE_TYPE")

    portfolio_usdc: float = Field(default=10_000, alias="PORTFOLIO_USDC")
    max_position_pct: float = Field(default=0.03, alias="MAX_POSITION_PCT")
    max_daily_drawdown_pct: float = Field(default=0.06, alias="MAX_DAILY_DRAWDOWN_PCT")
    max_consecutive_losses: int = Field(default=8, alias="MAX_CONSECUTIVE_LOSSES")
    min_edge_bps: float = Field(default=12, alias="MIN_EDGE_BPS")
    max_signal_latency_ms: int = Field(default=3000, alias="MAX_SIGNAL_LATENCY_MS")
    kelly_fraction: float = Field(default=0.5, alias="KELLY_FRACTION")

    openbb_api_key: str = Field(default="", alias="OPENBB_API_KEY")
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str = Field(default="", alias="TELEGRAM_CHAT_ID")

    @property
    def parsed_binance_symbols(self) -> list[str]:
        return [s.strip().lower() for s in self.binance_symbols.split(",") if s.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
