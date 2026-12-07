"""HubSpot CRM connector — search, create, and update deals."""
import logging
from typing import Optional, Any

logger = logging.getLogger("granola-hubspot")

# Default sales pipeline stage IDs, in order. Both closed stages rank last.
_STAGE_RANK = {
    "appointmentscheduled": 1,
    "qualifiedtobuy": 2,
    "presentationscheduled": 3,
    "decisionmakerboughtin": 4,
    "contractsent": 5,
    "closedwon": 6,
    "closedlost": 6,
}


def stage_moves_forward(current: Optional[str], new: Optional[str]) -> bool:
    """True when `new` is later than `current` in the default pipeline.

    A deal never moves backwards, a closed deal never moves, and a stage outside the default
    pipeline (or a missing one) is left alone.
    """
    if current not in _STAGE_RANK or new not in _STAGE_RANK:
        return False
    return _STAGE_RANK[new] > _STAGE_RANK[current]


class HubSpotConnector:
    """HubSpot deal management."""

    def __init__(self, actions: Any, user_id: str, connection_name: str):
        """Initialize with the Scalekit actions client, user identifier and Connection Name."""
        self.actions = actions
        self.user_id = user_id
        self.connection_name = connection_name

    def search_deals(self, company: str, limit: int = 3) -> list[dict]:
        """Search for existing deals by company name."""
        try:
            result = self.actions.execute_tool(
                tool_name="hubspot_deals_search",
                identifier=self.user_id,
                connection_name=self.connection_name,
                tool_input={"query": company, "limit": limit, "properties": ["dealname", "dealstage"]},
            )
            return (result.data or {}).get("results", [])
        except Exception as e:
            logger.error(f"Failed to search deals: {e}")
            return []

    def create_deal(self, deal_name: str, stage: str, amount: Optional[int] = None) -> Optional[str]:
        """Create a new deal in HubSpot."""
        try:
            result = self.actions.execute_tool(
                tool_name="hubspot_deal_create",
                identifier=self.user_id,
                connection_name=self.connection_name,
                tool_input={
                    "dealname": deal_name,
                    "dealstage": stage,
                    "amount": amount or 0,
                },
            )
            deal_id = (result.data or {}).get("id")
            if deal_id:
                logger.info(f"Created deal: {deal_name} (id={deal_id})")
            return deal_id
        except Exception as e:
            logger.error(f"Failed to create deal: {e}")
            return None

    def update_deal_stage(self, deal_id: str, stage: str) -> bool:
        """Set an existing deal's stage in HubSpot."""
        try:
            self.actions.execute_tool(
                tool_name="hubspot_deal_update",
                identifier=self.user_id,
                connection_name=self.connection_name,
                tool_input={"deal_id": deal_id, "dealstage": stage},
            )
            logger.debug(f"Updated deal {deal_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update deal {deal_id}: {e}")
            return False

    def sync_deal(
        self, company: str, deal_name: str, stage: str, amount: Optional[int] = None
    ) -> tuple[Optional[str], str]:
        """Find the company's deal and move its stage forward, or create a deal at `stage`.

        The stage is set once: by create_deal for a new deal, or by update_deal_stage for a found
        deal, and only when `stage` is later in the default pipeline (see stage_moves_forward).
        Returns (deal_id, deal_name); deal_id is None on failure.
        """
        deals = self.search_deals(company)
        if not deals:
            return self.create_deal(deal_name, stage, amount), deal_name

        deal_id = deals[0]["id"]
        props = deals[0].get("properties") or {}
        name = props.get("dealname") or deal_id
        current = props.get("dealstage")
        logger.info(f"Found deal: {name} (id={deal_id}, stage={current})")
        if stage_moves_forward(current, stage):
            if self.update_deal_stage(deal_id, stage):
                logger.info(f"Deal {deal_id}: stage {current} → {stage}")
        elif unknown := [s for s in (current, stage) if s not in _STAGE_RANK]:
            logger.warning(
                f"Deal {deal_id}: stage left at {current!r}; not a default-pipeline stage: {', '.join(map(repr, unknown))}"
            )
        else:
            logger.info(f"Deal {deal_id}: stage left at {current} (not moving to {stage})")
        return deal_id, name
