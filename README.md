# Polymarket Latency Edge Bot (Paper-First)

Modular Python trading bot scaffold for exploiting latency mismatches between Binance real-time price moves and short-duration Polymarket binary contracts.

## Safety Notice

- **Paper trading is default** (`PAPER_TRADING=true`).
- Live mode is intentionally guarded and disabled from real order placement until additional validation gates are completed.
- Never commit private keys or secrets.

## Architecture (Six Layers)

1. **Brain** (`core/`): probability shift + Kelly sizing.
2. **Orchestration** (`core/orchestrator.py`, `agents/`): signal debate + risk approval + contract selection + execution handoff.
3. **Data & Signals** (`data/`): Binance WS ingestion, Polymarket market parsing, OpenBB + intel adapters.
4. **Market Intelligence** (`data/market_intel.py`): whale/scanner placeholders.
5. **Backtest & Simulation** (`backtest/`): replay engine + paper trading state.
6. **Execution** (`execution/`): paper execution + Polymarket client wrapper.

## Project Structure

```text
.
├── agents/
├── backtest/
├── config/
├── core/
├── data/
├── execution/
├── tests/
└── main.py
```

## Implemented in this phase

- Async Binance trade stream consumer for BTC/ETH with reconnect loop and latency capture.
- Polymarket market mapper for active short-duration BTC/ETH contracts (5-15 minute window).
- Contract selector that maps signal direction to YES/NO token IDs and limit price targets.
- Probability shift model with latency filter and weighted micro-move signal.
- Fractional Kelly sizing with confidence scaling and hard position cap.
- Risk manager with drawdown and consecutive-loss circuit breakers.
- Debate coordinator (Bull/Bear/Risk voting).
- Paper execution reports and guarded live-mode plumbing.
- Event-style backtest engine with KPI reporting (win-rate, expectancy, drawdown).
- Paper exchange simulator with orderbook-aware fill/slippage modeling.

## Quickstart

```bash
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## Environment

See `.env.example` for all configuration fields.
