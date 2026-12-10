# AGENTS.md: Competitive intelligence briefing agent (competitive-intelligence-briefing-agent)

Python agent: finds competitor mentions in recent Gong calls, reads each competitor's battlecard in Notion, and sends each rep a briefing as a Slack DM. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `GONG` (or `GONG_CONNECTOR`) | Gong | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `notionmcp` (or `NOTION_CONNECTOR`) | Notion MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slackmcp` (or `SLACK_CONNECTOR`) | Slack MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `GONG_USER`, `NOTION_USER`, `SLACK_USER` | Any stable ID the developer picks, often their email address | yes |
| `GONG_CONNECTOR`, `NOTION_CONNECTOR`, `SLACK_CONNECTOR` | The Connection Names above | no |
| `PMM_EMAIL` | The product marketer the run is for | yes |
| `NOTION_BATTLECARDS_PARENT_PAGE_ID` | The Notion page whose child pages are the battlecards, from its URL | yes |
| `COMPETITOR_NAMES` | Comma-separated competitors to track (default `Salesforce`) | yes |
| `LOOKBACK_DAYS` | How many days of Gong calls to search (default 7) | no |
| `GONG_WORKSPACE_ID` | A Gong workspace to limit the search to; empty searches all | no |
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
