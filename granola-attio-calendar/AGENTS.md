# AGENTS.md: Sales call prep agent (granola-attio-calendar)

Python agent: before each external meeting on Google Calendar, pulls past Granola notes and the Attio deal, writes a prep brief with Claude, and DMs it on Slack. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `googlecalendar` | Google Calendar | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `granolamcp` (or `GRANOLA_CONNECTOR`) | Granola MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `attio` | Attio | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slack` (or `SLACK_CONNECTOR`) | Slack | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `CALENDAR_USER`, `GRANOLA_USER`, `ATTIO_USER`, `SLACK_USER` | Any stable ID the developer picks, often their email address | yes |
| `AE_EMAIL` | The account executive whose calendar is read; filters out internal attendees | yes |
| `SLACK_CONNECTOR`, `GRANOLA_CONNECTOR` | The Connection Names above (samples `slack`, `granolamcp`) | `SLACK_CONNECTOR` yes |
| `SLACK_DM_USER` | Slack member ID of the person who gets the brief (`U0…`) | yes |
| `ANTHROPIC_API_KEY`, `CLAUDE_MODEL` | console.anthropic.com → API Keys | yes |
| `LOOKAHEAD_MINUTES`, `BRIEF_BEFORE_MINUTES`, `POLL_INTERVAL_MINUTES`, `POLLING_MODE` | Timing. `POLLING_MODE=false` runs once and exits (the default) | no |
| `BRIEF_STDOUT_FALLBACK` | `true` prints the brief when Slack is unavailable | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 run_flow.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
