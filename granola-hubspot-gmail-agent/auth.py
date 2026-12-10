"""Scalekit authorization check: every connection needs an ACTIVE connected account."""
import logging
from typing import Any, Callable, Optional

from scalekit.common.exceptions import ScalekitNotFoundException

logger = logging.getLogger("granola-hubspot")


def _check(actions: Any, connection_name: str, app_name: str, identifier: str) -> Optional[str]:
    """Return None when the connected account is ACTIVE, else the step that fixes it."""
    try:
        resp = actions.get_or_create_connected_account(
            connection_name=connection_name, identifier=identifier
        )
    except ScalekitNotFoundException:
        return (
            f"{connection_name}: no such connection. In the Scalekit dashboard, go to "
            f"AgentKit → Connections → Add connection, choose {app_name}, "
            f"and set Connection Name to exactly '{connection_name}'."
        )
    except Exception as e:
        return f"{connection_name}: could not check the connected account: {e}"

    status = resp.connected_account.status
    if status == "ACTIVE":
        logger.info(f"{connection_name}: ACTIVE")
        return None

    try:
        link = actions.get_authorization_link(
            connection_name=connection_name, identifier=identifier
        ).link
    except Exception as e:
        return f"{connection_name}: account '{identifier}' is {status}, and no link: {e}"
    return (
        f"{connection_name}: account '{identifier}' is {status}. "
        f"Sign in to {app_name} here (link expires in 5 minutes): {link}"
    )


def ensure_authorized(
    actions: Any,
    connections: list[tuple[str, str, str]],
    interactive: bool,
    wait: Callable[[str], str] = input,
) -> bool:
    """Check each (connection_name, app_name, identifier). Return True when all are ACTIVE.

    Every problem is reported in one pass, so a developer can fix them all at once.
    In a terminal, wait for Enter and check again. Without one (a coding agent, cron),
    print the steps and return False so the caller can stop with a clear exit code.
    """
    while True:
        problems = [p for c in connections if (p := _check(actions, *c))]
        if not problems:
            return True

        logger.warning(f"Authorization needed for {len(problems)} of {len(connections)} connections:")
        for i, problem in enumerate(problems, 1):
            logger.warning(f"  {i}. {problem}")

        if not interactive:
            logger.warning("Finish these steps, then run again: python run_flow.py")
            return False
        try:
            wait("Press Enter when done to check again (Ctrl+C to quit)... ")
        except EOFError:
            logger.warning("No input available. Finish these steps, then run again: python run_flow.py")
            return False
