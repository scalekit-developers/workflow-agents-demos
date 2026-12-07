# AGENTS.md: CRM AI agent (granola-hubspot-gmail-agent)

Python agent: reads recent Granola meeting notes, creates or updates a HubSpot deal, creates a Gmail **draft** follow-up, and posts a summary to Slack. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## Rules for coding agents
- Ask the developer for every credential, identifier and channel ID. Never invent one, never print a secret, never commit `.env`.
- Don't edit code to get past a failure. Report the printed step to the developer.
- `setup-agentkit` covers credentials and connections only. Don't move on to `integrate-agentkit`: the code is already written.

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app |
|---|---|---|
| `granolamcp` | Granola MCP | Scalekit's (nothing to register) |
| `hubspot` | HubSpot | Scalekit's |
| `gmail` | Gmail | **Your own Google OAuth client** (Gmail API on, Scalekit redirect URI, scope `gmail.compose`) |
| `slack` (or `SLACK_CONNECTOR`) | Slack | Scalekit's |

Names must match exactly; only Slack's is configurable. The run creates a connected account per identifier and prints a link for each one not ACTIVE.
## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials | yes |
| `GRANOLA_USER`, `HUBSPOT_USER`, `GMAIL_USER`, `SLACK_USER` | Any stable ID the developer picks (often one value for all four) | yes |
| `SLACK_CHANNEL` | Test channel ID (`C…`) from the Slack channel URL | yes |
| `SLACK_CONNECTOR` | Slack Connection Name, default `slack` | no |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | openrouter.ai; empty key = rule-based extraction | no |
| `LOG_LEVEL` | `DEBUG`/`INFO`/`WARNING`/`ERROR`, default `INFO` | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run_flow.py
```

## Expected output
Without a terminal (a coding agent), any missing connection or account that isn't ACTIVE stops the run with **exit code 3** and numbered steps. Give the developer the steps and links (they expire in 5 minutes), wait until they say they're done, then run again:
```
W: Authorization needed for 4 of 4 connections:
W:   1. granolamcp: no such connection. In the Scalekit dashboard, go to AgentKit → Connections → Add connection, choose Granola MCP, and set Connection Name to exactly 'granolamcp'.
W:   2. hubspot: account 'you@example.com' is PENDING_AUTH. Sign in to HubSpot here (link expires in 5 minutes): https://…
W: Finish these steps, then run again: python run_flow.py
```
When all four are ACTIVE: `Found N meeting(s)`, `Created deal …` or `Found deal …`, `Draft created …`, `Posted to Slack (ts=…)`, `Flow complete ✓`, exit 0. Exit 2 means no Granola meeting with content in the last 30 days.

## Safe first run
Gmail only creates drafts, nothing is sent. Use a HubSpot developer test account (deals get created), a test Slack channel, and fake contact emails in test meetings.

## Scalekit calls and tools
`ScalekitClient(...).actions`: `get_or_create_connected_account`, `get_authorization_link`, `execute_tool(tool_name, identifier, connection_name, tool_input)`. Tools: `granolamcp_list_meetings`, `granolamcp_get_meeting_transcript`, `granolamcp_query_granola_meetings`, `hubspot_deals_search`, `hubspot_deal_create`, `hubspot_deal_update`, `gmail_create_draft`, `slack_send_message`.

## How to adapt
- Swap an app: add a class in `connectors/`, its Connection Name in `settings.py`, and a row in `run_flow.py`'s `connections`. Find tool names at https://docs.scalekit.com/agentkit/connectors.md.
- Extraction: set `OPENROUTER_API_KEY`, or edit `extraction.py`. Schedule: run it from cron; it exits 3 rather than waiting for authorization.

## Gotchas
- Gmail stays PENDING_AUTH forever if its connection has no Google Client ID and secret. Google's "Personal mode" client avoids app verification and 7-day token expiry: https://support.google.com/cloud/answer/15544987
- Granola: the free Basic plan works (last 30 days, no transcripts, so the code falls back to a notes query). Notes come from the workspace selected in the Granola app, and only live-recorded meetings exist. Setup: https://docs.granola.ai/help-center/sharing/integrations/mcp
- HubSpot: choose the test account in HubSpot's account chooser. Default-pipeline stage IDs only. Test accounts: https://developers.hubspot.com/docs/getting-started/account-types
- Slack: ACTIVE doesn't guarantee posting. Invite the app to the channel if it posts as a bot.
- An expired token shows as an account that isn't ACTIVE: run again for a fresh link.
