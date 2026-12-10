"""Scalekit OAuth handling for connectors."""
from scalekit.common.exceptions import ScalekitNotFoundException


def ensure_authorized(connect, connector_name: str, user_id: str) -> bool:
    """Check connector status. Return True if ACTIVE, False otherwise (no interactive prompt)."""
    try:
        resp = connect.get_or_create_connected_account(
            connection_name=connector_name, identifier=user_id
        )
    except ScalekitNotFoundException:
        print(f"\nConnection '{connector_name}' not found. In the Scalekit dashboard, go to "
              f"AgentKit → Connections and add it with exactly that Connection Name.\n")
        return False
    except Exception as e:
        print(f"\nCould not check {connector_name}: {e}\n")
        return False
    if resp.connected_account.status != "ACTIVE":
        try:
            link = connect.get_authorization_link(
                connection_name=connector_name, identifier=user_id
            ).link
        except Exception as e:
            print(f"\nNot authorized for {connector_name}, and no link: {e}\n")
            return False
        print(f"\nNot authorized for {connector_name}. Open:\n{link}\n")
        return False
    return True


def get_token(connect, connector_name: str, user_id: str) -> str:
    """Get fresh OAuth access token for connector. Requires ensure_authorized() first."""
    resp = connect.get_or_create_connected_account(
        connection_name=connector_name, identifier=user_id
    )
    if resp.connected_account.status != "ACTIVE":
        raise ValueError(f"Connector {connector_name} is not ACTIVE. Run authorization first.")
    return resp.connected_account.access_token
