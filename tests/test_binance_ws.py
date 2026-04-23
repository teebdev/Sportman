from types import SimpleNamespace

from data.binance_ws import BinanceTradeStream


def test_binance_ws_url_uses_ws_path() -> None:
    settings = SimpleNamespace(binance_ws_url="wss://stream.binance.com:9443/ws", parsed_binance_symbols=["btcusdt"])
    stream = BinanceTradeStream(settings)

    assert stream._stream_url().startswith("wss://stream.binance.com:9443/ws/")
    assert "btcusdt@trade" in stream._stream_url()
