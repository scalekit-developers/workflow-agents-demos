"""Gong connector for fetching sales calls.

Tool names and inputs follow https://docs.scalekit.com/agentkit/connectors/gong/.
Response fields follow Gong's API (`calls` from List Calls, `callTranscripts` from
Get Call Transcripts).
"""
from datetime import datetime, timedelta, timezone


class GongConnector:
    """Fetch calls from Gong."""

    def __init__(self, connect, user_id: str):
        self.actions = connect
        self.user_id = user_id

    def _tool(self, tool_name: str, tool_input: dict) -> dict:
        result = self.actions.execute_tool(
            tool_name=tool_name,
            identifier=self.user_id,
            tool_input=tool_input,
            connection_name="gong",
        )
        return result.data or {}

    def list_calls(self, limit: int = 10) -> list:
        """Fetch the last day's calls, each with its transcript as plain text."""
        since = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        calls = self._tool("gong_calls_list", {"from_date_time": since}).get("calls", [])[:limit]
        if not calls:
            return []
        transcripts = self._tool(
            "gong_calls_transcript_get", {"call_ids": [c["id"] for c in calls if c.get("id")]}
        ).get("callTranscripts", [])
        text = {
            t.get("callId"): " ".join(
                s.get("text", "") for part in t.get("transcript", []) for s in part.get("sentences", [])
            )
            for t in transcripts
        }
        for call in calls:
            call["transcript"] = text.get(call.get("id"), "")
        return calls

    def get_call_details(self, call_id: str) -> dict:
        """Get basic data for one call."""
        return self._tool("gong_call_get", {"id": call_id})
