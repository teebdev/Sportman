from dataclasses import dataclass

from core.models import EdgeSignal


@dataclass(slots=True)
class DebateResult:
    should_trade: bool
    reason: str


class BullAgent:
    def vote(self, signal: EdgeSignal) -> bool:
        return signal.implied_prob_shift > 0 and signal.confidence >= 0.20


class BearAgent:
    def vote(self, signal: EdgeSignal) -> bool:
        return signal.implied_prob_shift < 0 and signal.confidence >= 0.20


class RiskAgent:
    def vote(self, signal: EdgeSignal) -> bool:
        return abs(signal.implied_prob_shift) <= 0.35 and signal.confidence >= 0.20


class DebateCoordinator:
    """Simple multi-agent consensus placeholder for later LLM/AI expansion."""

    def __init__(self) -> None:
        self.bull = BullAgent()
        self.bear = BearAgent()
        self.risk = RiskAgent()

    def evaluate(self, signal: EdgeSignal) -> DebateResult:
        risk_ok = self.risk.vote(signal)
        directional_ok = self.bull.vote(signal) or self.bear.vote(signal)

        if not risk_ok:
            return DebateResult(False, "risk agent veto")
        if not directional_ok:
            return DebateResult(False, "no directional consensus")

        return DebateResult(True, "consensus reached")
