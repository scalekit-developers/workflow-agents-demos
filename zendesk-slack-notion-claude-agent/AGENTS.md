# AGENTS.md: Support triage agent (zendesk-slack-notion-claude-agent)

Python agent: triages new Zendesk tickets: classifies each one, searches a Notion knowledge base, routes it to a Slack channel by category, and updates the ticket. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `zendesk` | Zendesk | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slack` (or `SLACK_CONNECTOR`) | Slack | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `notion` | Notion | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `ZENDESK_USER`, `SLACK_USER`, `NOTION_USER` | Any stable ID the developer picks, often their email address | yes |
| `SLACK_CONNECTOR` | The Slack Connection Name above | no |
| `SUPPORT_EMAIL` | Read into the config, but no step uses it yet (default `ZENDESK_USER`) | no |
| `NOTION_DB_ID` | The knowledge-base database, from its URL; empty searches every page the connection can see | no |
| `CHANNEL_BUG`, `CHANNEL_BILLING`, `CHANNEL_FEATURE`, `CHANNEL_HOWTO`, `CHANNEL_ACCOUNT`, `FALLBACK_CHANNEL` | The Slack channel per ticket category | no |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | openrouter.ai → Keys. Unset, classification stays rule-based | no |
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
