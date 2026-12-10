# AGENTS.md: Revenue forecast commentary agent (revenue-forecast-commentary-agent)

Python agent: reads open pipeline from Salesforce and HubSpot, posts forecast commentary to Slack when the pipeline changes, and logs a snapshot per stage to Google Sheets. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `salesforce-1` (or `SALESFORCE_CONNECTOR`) | Salesforce | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `hubspot` (or `HUBSPOT_CONNECTOR`) | HubSpot | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slackmcp` (or `SLACK_CONNECTOR`) | Slack MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `googlesheets` (or `GOOGLE_SHEETS_CONNECTOR`) | Google Sheets | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `SALESFORCE_USER`, `HUBSPOT_USER`, `SLACK_USER`, `GOOGLE_SHEETS_USER` | Any stable ID the developer picks, often their email address | yes |
| `SALESFORCE_CONNECTOR`, `HUBSPOT_CONNECTOR`, `SLACK_CONNECTOR`, `GOOGLE_SHEETS_CONNECTOR` | The Connection Names above | no |
| `ANALYST_EMAIL` | The analyst the cycle is labelled under | yes |
| `GOOGLE_SHEETS_SPREADSHEET_ID` | An existing spreadsheet's ID, from its URL | yes |
| `GOOGLE_SHEETS_TAB_NAME` | The tab to log to; created if missing (default `Forecast Log`) | no |
| `SLACK_CHANNEL` | A channel name or ID to post to (default `#revenue-ops`) | no |
| `FORECAST_PERIOD` | A label such as `Q3 2026`; empty means the current ISO week | no |
| `QUOTA_TARGET`, `COVERAGE_RATIO_TARGET`, `STALE_DEAL_DAYS` | Quota, coverage multiple and stale-deal age for the at-risk flags | no |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | openrouter.ai → Keys. Unset, the commentary stays rule-based | no |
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
