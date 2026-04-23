class OpenBBAdapter:
    """Placeholder adapter for macro/on-chain enrichment using OpenBB."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def get_macro_snapshot(self) -> dict:
        return {"status": "not_implemented"}
