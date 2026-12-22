# sk_connectors.py — Scalekit client: tool execution + OAuth token access

import logging
import os
import sys
from typing import Any, Dict, Optional
from scalekit import ScalekitClient
from scalekit.common.exceptions import ScalekitNotFoundException
from dotenv import load_dotenv

load_dotenv()

_client: Optional[ScalekitClient] = None
log = logging.getLogger("scheduling-agent")


def _get_client() -> ScalekitClient:
    global _client
    if _client is None:
        env_url = os.getenv("SCALEKIT_ENVIRONMENT_URL", "").strip()
        client_id = os.getenv("SCALEKIT_CLIENT_ID", "").strip()
        client_secret = os.getenv("SCALEKIT_CLIENT_SECRET", "").strip()
        missing = [k for k, v in {
            "SCALEKIT_ENVIRONMENT_URL": env_url,
            "SCALEKIT_CLIENT_ID": client_id,
            "SCALEKIT_CLIENT_SECRET": client_secret,
        }.items() if not v]
        if missing:
            raise RuntimeError(f"Missing required env vars: {', '.join(missing)}")
        _client = ScalekitClient(
            env_url=env_url,
            client_id=client_id,
            client_secret=client_secret,
        )
    return _client


def execute_tool(tool_name: str, params: Dict[str, Any], identifier: str,
                 connection_name: str) -> Any:
    """Call a Scalekit connector tool by name on one connection and return .data."""
    client = _get_client()
    resp = client.actions.execute_tool(
        tool_name=tool_name,
        tool_input=params,
        identifier=identifier,
        connection_name=connection_name,
    )
    return resp.data if hasattr(resp, "data") else resp


def get_access_token(connection_name: str, identifier: str) -> str:
    """
    Fetch a fresh OAuth access token via Scalekit for operations that
    don't have a named connector tool (e.g. gmail draft, mark-read).
    Scalekit auto-refreshes the token on every call.
    """
    client = _get_client()
    resp = client.actions.get_connected_account(
        connection_name=connection_name,
        identifier=identifier,
    )
    account = resp.connected_account
    if account.status != "ACTIVE":
        raise RuntimeError(
            f"'{connection_name}' not ACTIVE for '{identifier}' — "
            f"authorize via Scalekit dashboard first."
        )
    auth = account.authorization_details
    if not isinstance(auth, dict):
        raise RuntimeError(
            f"No authorization details for '{connection_name}' / '{identifier}' — "
            f"connector may use non-OAuth credentials."
        )
    if "oauth_token" not in auth:
        raise RuntimeError(
            f"No oauth_token in authorization details for '{connection_name}' / '{identifier}' — "
            f"connector may use non-OAuth credentials."
        )
    oauth_token = auth.get("oauth_token")
    if not isinstance(oauth_token, dict) or "access_token" not in oauth_token:
        raise RuntimeError(
            f"Invalid oauth_token structure for '{connection_name}' / '{identifier}'."
        )
    return oauth_token["access_token"]


def _first_line(exc: Exception) -> str:
    return (str(exc).strip().splitlines() or [type(exc).__name__])[0]


def check_connection(connection_name: str, identifier: str) -> bool:
    """Create the account if missing. Return True when ACTIVE; otherwise log one line
    (an authorization link, or what to fix) and return False. Never raises."""
    try:
        client = _get_client()
        resp = client.actions.get_or_create_connected_account(
            connection_name=connection_name,
            identifier=identifier,
        )
    except ScalekitNotFoundException:
        log.error("Connection '%s' not found. In the Scalekit dashboard, go to AgentKit → "
                  "Connections and add it with exactly that Connection Name.", connection_name)
        return False
    except Exception as exc:
        log.error("Failed to check %s for %s: %s", connection_name, identifier, _first_line(exc))
        return False

    status = resp.connected_account.status
    if status == "ACTIVE":
        log.info("✔  %s connected for %s", connection_name, identifier)
        return True
    try:
        link = client.actions.get_authorization_link(
            connection_name=connection_name,
            identifier=identifier,
        ).link
        log.warning("⚠  %s for %s is %s. Authorize: %s", connection_name, identifier, status, link)
    except Exception as exc:
        log.warning("⚠  %s for %s is %s. Authorize it in the Scalekit dashboard (%s)",
                    connection_name, identifier, status, _first_line(exc))
    return False


def ensure_connected(connection_names, identifier: str) -> bool:
    """Check every connection. With a terminal, wait once for the developer to
    authorize and check again; without one (a coding agent), return False so the
    run stops."""
    pending = [n for n in connection_names if not check_connection(n, identifier)]
    if pending and sys.stdin.isatty():
        try:
            input("Press Enter after completing authorization...")
        except (EOFError, KeyboardInterrupt):
            return False
        pending = [n for n in pending if not check_connection(n, identifier)]
    return not pending
