# AGENTS.md: Deal room sync agent (deal-room-sync-agent)

Python agent: reads a Salesforce opportunity and the Slack messages about it, and syncs a summary to a deal room doc in Google Drive. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `salesforce-1` (or `SALESFORCE_CONNECTOR`) | Salesforce | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slackmcp` (or `SLACK_CONNECTOR`) | Slack MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `googledrive` (or `GOOGLE_DRIVE_CONNECTOR`) | Google Drive | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `SALESFORCE_USER`, `SLACK_USER`, `GOOGLE_DRIVE_USER` | Any stable ID the developer picks, often their email address | yes |
| `SALESFORCE_CONNECTOR`, `SLACK_CONNECTOR`, `GOOGLE_DRIVE_CONNECTOR` | The Connection Names above | no |
| `AE_EMAIL` | The account executive the run is for | yes |
| `OPPORTUNITY_ID` or `OPPORTUNITY_NAME` | The Salesforce opportunity to sync (ID, or a name substring) | yes, one of them |
| `DEAL_ROOM_DOC_ID` or `DEAL_ROOM_DOC_NAME`, `DEAL_ROOM_FOLDER_ID` | An existing Drive file, or a doc name to find or create (in that folder) | yes, one of the first two |
| `SLACK_CHANNEL_ID`, `SLACK_SEARCH_KEYWORD`, `SLACK_MESSAGE_LIMIT` | Where to read Slack messages. Unset, it searches every channel for the opportunity name | no |
| `POLLING_MODE`, `POLL_INTERVAL_MINUTES` | `false` runs once and exits (the default) | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 run_flow.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
