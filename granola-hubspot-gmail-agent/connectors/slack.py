"""Slack connector — post messages to channels."""
import logging
from typing import Optional, Any

logger = logging.getLogger("granola-hubspot")


class SlackConnector:
    """Slack messaging."""

    def __init__(self, actions: Any, user_id: str, connection_name: str):
        """Initialize with the Scalekit actions client, user identifier and Connection Name."""
        self.actions = actions
        self.user_id = user_id
        self.connection_name = connection_name

    def send_message(self, channel: str, text: str) -> Optional[str]:
        """Post a message to a Slack channel. Returns the message timestamp, or None on failure."""
        try:
            result = self.actions.execute_tool(
                tool_name="slack_send_rich_message",
                identifier=self.user_id,
                connection_name=self.connection_name,
                tool_input={"channel": channel, "text": text},
            )
            data = result.data or {}
            # Slack reports errors such as missing_scope or not_in_channel inside a 2xx response.
            if data.get("ok") is False:
                logger.error(f"Slack refused the post: {data.get('error', 'unknown error')}")
                return None
            ts = data.get("ts")
            if ts:
                logger.info(f"Posted to Slack (ts={ts})")
            else:
                logger.warning(f"Slack response had no ts; check {channel} for the post")
            return ts
        except Exception as e:
            logger.error(f"Failed to post to Slack: {e}")
            return None

    def format_summary(
        self,
        title: str,
        summary: str,
        next_step: str,
        action_items: list[str],
        deal_name: str,
        deal_id: str,
    ) -> str:
        """Format meeting summary for Slack."""
        action_str = "\n".join(f"• {a}" for a in action_items) if action_items else "• None"
        return (
            f"📞 *{title}*\n\n"
            f"{summary}\n\n"
            f"*Next Step:* {next_step}\n\n"
            f"*Action Items:*\n{action_str}\n\n"
            f"*Deal:* {deal_name} (id={deal_id})"
        )
