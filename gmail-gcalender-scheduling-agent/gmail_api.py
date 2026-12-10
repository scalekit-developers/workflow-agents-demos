# gmail_api.py — Gmail via Scalekit connector tools only

from __future__ import annotations
from typing import Dict, List

from sk_connectors import execute_tool

GMAIL_CONNECTION = "gmail"  # Connection Name in Scalekit → AgentKit → Connections


def fetch_emails(identifier: str, query: str, max_results: int = 20) -> List[Dict]:
    data = execute_tool(
        "gmail_fetch_mails",
        {"query": query, "max_results": max_results},
        identifier,
        GMAIL_CONNECTION,
    )
    if isinstance(data, dict):
        return data.get("messages") or []
    return []


def get_message(identifier: str, message_id: str) -> Dict:
    data = execute_tool(
        "gmail_get_message_by_id",
        {"message_id": message_id, "format": "full"},
        identifier,
        GMAIL_CONNECTION,
    )
    if isinstance(data, dict):
        return data.get("message") or data
    return {}


def create_draft(identifier: str, to: str, subject: str, body: str) -> Dict:
    data = execute_tool(
        "gmail_create_draft",
        {"to": to, "subject": subject, "body": body, "content_type": "text/plain"},
        identifier,
        GMAIL_CONNECTION,
    )
    return data if isinstance(data, dict) else {}


def mark_read(identifier: str, message_id: str) -> None:
    execute_tool(
        "gmail_modify_message_labels",
        {
            "message_id": message_id,
            "remove_label_ids": ["UNREAD"],
        },
        identifier,
        GMAIL_CONNECTION,
    )
