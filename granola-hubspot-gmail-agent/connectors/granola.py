"""Granola MCP connector — fetch meetings, transcripts, and notes."""
import html
import json
import re
import logging
from typing import Optional, Any

logger = logging.getLogger("granola-hubspot")

# One opening <meeting …> tag per meeting (not <meetings_data>); quoted values may contain ">".
_MEETING_TAG = re.compile(r"""<meeting\b((?:[^>"]|"[^"]*")*)>""")
_ATTRIBUTE = re.compile(r'(?<![\w-])(\w+)="([^"]*)"')


def parse_meetings(text: str) -> list[dict]:
    """Parse list_meetings text into {id, title} pairs, both read from the same <meeting> tag.

    A tag without an id or a title is skipped, so ids and titles can't shift onto the wrong meeting.
    """
    meetings = []
    for tag in _MEETING_TAG.finditer(text):
        attrs = dict(_ATTRIBUTE.findall(tag.group(1)))
        if attrs.get("id") and attrs.get("title"):
            meetings.append({"id": attrs["id"], "title": html.unescape(attrs["title"])})
        else:
            logger.warning(f"Skipping a Granola meeting without an id or title (id={attrs.get('id')!r})")
    return meetings


class GranolaConnector:
    """Granola meeting data fetcher."""

    def __init__(self, actions: Any, user_id: str, connection_name: str):
        """Initialize with the Scalekit actions client, user identifier and Connection Name."""
        self.actions = actions
        self.user_id = user_id
        self.connection_name = connection_name

    def list_meetings(self, limit: int = 3) -> list[dict]:
        """Fetch recent meetings (the tool's default range, the last 30 days), first `limit` only."""
        try:
            result = self.actions.execute_tool(
                tool_name="granolamcp_list_meetings",
                identifier=self.user_id,
                connection_name=self.connection_name,
                tool_input={},
            )
            meetings_text = "".join(
                c.get("text", "")
                for c in (result.data or {}).get("content", [])
                if isinstance(c, dict)
            )
            return parse_meetings(meetings_text)[:limit]
        except Exception as e:
            logger.error(f"Failed to list meetings: {e}")
            return []

    def get_transcript(self, meeting_id: str) -> str:
        """Fetch meeting transcript from Granola."""
        try:
            result = self.actions.execute_tool(
                tool_name="granolamcp_get_meeting_transcript",
                identifier=self.user_id,
                connection_name=self.connection_name,
                tool_input={"meeting_id": meeting_id},
            )
            tx_raw = "".join(
                c.get("text", "")
                for c in (result.data or {}).get("content", [])
                if isinstance(c, dict)
            ).strip()

            try:
                return json.loads(tx_raw).get("transcript") or ""
            except (json.JSONDecodeError, AttributeError):
                return tx_raw
        except Exception as e:
            logger.debug(f"Failed to get transcript for {meeting_id}: {e}")
            return ""

    def query_notes(self, query: str) -> str:
        """Query Granola meeting notes as fallback."""
        try:
            result = self.actions.execute_tool(
                tool_name="granolamcp_query_granola_meetings",
                identifier=self.user_id,
                connection_name=self.connection_name,
                tool_input={"query": query},
            )
            return "".join(
                c.get("text", "")
                for c in (result.data or {}).get("content", [])
                if isinstance(c, dict)
            ).strip()
        except Exception as e:
            logger.debug(f"Failed to query notes: {e}")
            return ""

    def fetch_meeting_content(self, meeting_id: str, title: str) -> Optional[str]:
        """Fetch transcript or notes for a meeting, with fallback."""
        content = self.get_transcript(meeting_id)
        if len(content) < 30:
            logger.debug("Transcript empty — querying note content")
            content = self.query_notes(title)
        if len(content) < 30:
            logger.warning(f"No content found for {title}")
            return None
        logger.debug(f"Content: {len(content)} chars")
        return content
