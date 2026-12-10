# calendar_api.py — Google Calendar via Scalekit connector tools

from __future__ import annotations
from datetime import datetime, timedelta
from typing import Any, Dict, List, Tuple
import pytz

from sk_connectors import execute_tool
from slotting import derive_busy, overlaps, iso

PRIMARY_CALENDAR_ID = "primary"
CALENDAR_CONNECTION = "googlecalendar"  # Connection Name in Scalekit → AgentKit → Connections


def get_primary_calendar_id(identifier: str) -> str:
    try:
        data = execute_tool("googlecalendar_list_calendars", {}, identifier, CALENDAR_CONNECTION)
    except Exception:
        return PRIMARY_CALENDAR_ID

    cals = []
    if isinstance(data, dict):
        cals = data.get("calendars") or data.get("items") or []
    elif isinstance(data, list):
        cals = data
    for c in cals:
        if isinstance(c, dict) and str(c.get("primary", "")).lower() == "true":
            return c.get("id", PRIMARY_CALENDAR_ID)
    return cals[0].get("id", PRIMARY_CALENDAR_ID) if cals else PRIMARY_CALENDAR_ID


def list_events(identifier: str, calendar_id: str,
                time_min: str, time_max: str, max_results: int = 250) -> List[Dict]:
    data = execute_tool(
        "googlecalendar_list_events",
        {
            "calendar_id": calendar_id,
            "time_min": time_min,
            "time_max": time_max,
            "single_events": True,
            "order_by": "startTime",
            "max_results": max_results,
        },
        identifier,
        CALENDAR_CONNECTION,
    )
    if isinstance(data, dict):
        return data.get("items") or data.get("events") or []
    if isinstance(data, list):
        return data
    return []


def get_busy_slots(identifier: str, time_min: str, time_max: str,
                   local_tz: pytz.BaseTzInfo) -> List[Tuple[datetime, datetime]]:
    cal_id = get_primary_calendar_id(identifier)
    events = list_events(identifier, cal_id, time_min, time_max)
    return derive_busy(events, local_tz)


def create_event(identifier: str, calendar_id: str, event: Dict[str, Any]) -> Dict:
    start_dt = (event.get("start") or {}).get("dateTime") or event.get("start_datetime")
    end_dt   = (event.get("end")   or {}).get("dateTime") or event.get("end_datetime")
    tz       = ((event.get("start") or {}).get("timeZone")
                or (event.get("end") or {}).get("timeZone")
                or event.get("time_zone", "UTC"))

    if not start_dt or not end_dt:
        raise ValueError("create_event: start/end datetime required")

    # Conflict check — query only around the requested event window
    local_tz = pytz.timezone(tz)
    s = datetime.fromisoformat(start_dt)
    e = datetime.fromisoformat(end_dt)
    if not s.tzinfo:
        s = local_tz.localize(s)
    if not e.tzinfo:
        e = local_tz.localize(e)
    busy = get_busy_slots(
        identifier,
        iso(s - timedelta(hours=1)),
        iso(e + timedelta(hours=1)),
        local_tz,
    )
    for b0, b1 in busy:
        if overlaps(s, e, b0, b1):
            return {"error": "Conflict with existing event — choose another time."}

    attendee_emails = []
    for a in event.get("attendees") or []:
        if isinstance(a, dict) and a.get("email"):
            attendee_emails.append(a["email"])
        elif isinstance(a, str):
            attendee_emails.append(a)

    # The tool takes a start time and a duration, not an end time.
    duration_min = max(1, int((e - s).total_seconds() // 60))

    data = execute_tool(
        "googlecalendar_create_event",
        {
            "calendar_id": calendar_id,
            "summary": event.get("summary", "Meeting"),
            "description": event.get("description", ""),
            "start_datetime": start_dt,
            "event_duration_minutes": duration_min,
            "timezone": tz,
            "attendees_emails": attendee_emails,
            "send_updates": event.get("sendUpdates", "all") != "none",
        },
        identifier,
        CALENDAR_CONNECTION,
    )
    if not isinstance(data, dict):
        return {}
    # Scalekit wraps the response: {"event": {...}} — unwrap it
    return data.get("event") or data
