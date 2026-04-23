from dataclasses import dataclass

from core.models import EdgeSignal, PositionDecision
from data.polymarket_markets import PolymarketContract, PolymarketMarketMapper, synthetic_quote


@dataclass(slots=True)
class SelectedTrade:
    contract: PolymarketContract
    token_id: str
    limit_price: float
    expected_edge: float


class ContractSelector:
    def __init__(self, mapper: PolymarketMarketMapper):
        self.mapper = mapper

    def choose(
        self,
        signal: EdgeSignal,
        decision: PositionDecision,
        contracts: list[PolymarketContract],
    ) -> SelectedTrade | None:
        contract = self.mapper.select_contract(signal.symbol, contracts)
        if contract is None:
            return None

        fair = min(max(0.5 + signal.implied_prob_shift, 0.02), 0.98)
        quote = synthetic_quote(fair)

        is_long = signal.implied_prob_shift > 0
        token_id = contract.token_id_yes if is_long else contract.token_id_no
        # passive, edge-preserving limit target
        limit_price = quote["bid"] if is_long else (1 - quote["ask"])

        return SelectedTrade(
            contract=contract,
            token_id=token_id,
            limit_price=round(limit_price, 4),
            expected_edge=signal.implied_prob_shift,
        )
