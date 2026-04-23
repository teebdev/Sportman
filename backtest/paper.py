from dataclasses import dataclass, field


@dataclass
class PaperPosition:
    symbol: str
    side: str
    size_usdc: float
    entry_prob: float


@dataclass
class PaperTradingSession:
    trades: int = 0
    realized_pnl: float = 0.0
    positions: list[PaperPosition] = field(default_factory=list)

    def record_entry(self, symbol: str, side: str, size_usdc: float, entry_prob: float) -> None:
        self.positions.append(PaperPosition(symbol, side, size_usdc, entry_prob))
        self.trades += 1

    def record_exit(self, symbol: str, exit_prob: float) -> None:
        remaining: list[PaperPosition] = []
        for pos in self.positions:
            if pos.symbol != symbol:
                remaining.append(pos)
                continue
            pnl = (exit_prob - pos.entry_prob) * pos.size_usdc
            if pos.side.upper().endswith("SELL"):
                pnl *= -1
            self.realized_pnl += pnl
        self.positions = remaining

    def summary(self) -> dict:
        return {
            "trades": self.trades,
            "open_positions": len(self.positions),
            "realized_pnl": round(self.realized_pnl, 4),
        }
