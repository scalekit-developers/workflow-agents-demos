# AGENTS.md: CRM AI agent (granola-hubspot-gmail-agent)

Python agent: reads recent Granola meeting notes, creates or updates a HubSpot deal, creates a Gmail **draft** follow-up, and posts a summary to Slack. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
1. Install Scalekit's setup skill: `npx skills add scalekit-inc/authstack --skill setup-agentkit`, then read `.agents/skills/setup-agentkit/SKILL.md`. This example's code is complete, so the skill's part is the dashboard: where the API credentials live, and how to set up the connections below. Step 2 is how the credentials reach `.env`.
   Done when: `.agents/skills/setup-agentkit/SKILL.md` exists.
2. Run `cp .env.example .env`. The developer pastes the three `SCALEKIT_` values into `.env` themselves. Ask them for the other values in the env table, and write those in.
   Done when: `diff <(grep '^SCALEKIT_' .env.example) <(grep '^SCALEKIT_' .env) | grep -c '^>'` prints 3 (all three changed from the samples) and every required variable has a value. These commands print counts only; values stay in `.env`.
3. The developer creates each connection below in the Scalekit dashboard, with exactly that Connection Name.
   Done when: they confirm each one.
4. Run the "Setup and run" commands.
   Done when: the output matches "Expected output". An authorization stop is part of the flow. Give the developer each printed step and link, wait for them, then run again.

When a run fails, give the developer the printed message and its next step. Fixes belong in their dashboard, accounts or `.env`; the code stays as cloned.

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `granolamcp` | Granola MCP | Scalekit's. Free Basic plan works: last 30 days, no transcripts (the code falls back to a notes query). [Granola MCP docs](https://docs.granola.ai/help-center/sharing/integrations/mcp) |
| `hubspot` | HubSpot | Scalekit's. Permissions must include `crm.objects.deals.read` and `crm.objects.deals.write` |
| `gmail` | Gmail | **Your own Google OAuth client**: Gmail API on, the connection's redirect URI, scope `https://www.googleapis.com/auth/gmail.compose`. [Personal mode](https://support.google.com/cloud/answer/15544987) skips verification |
| `slack` (or `SLACK_CONNECTOR`) | Slack | Scalekit's. Scope `chat:write`; the bot or user must be a member of `SLACK_CHANNEL` |

Names must match exactly; only Slack's is configurable. The run creates a connected account per identifier and prints a link for each one not ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `GRANOLA_USER`, `HUBSPOT_USER`, `GMAIL_USER`, `SLACK_USER` | Any stable ID the developer picks, often their email address for all four. `GMAIL_USER` must be an **email address**: drafts go to it when a meeting has no contact email | yes |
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
Without a terminal (a coding agent), a missing connection or an account that isn't ACTIVE stops the run with **exit code 3**. Give the developer the steps and links (they expire in 5 minutes), wait until they're done, then run again:
```
[10:15:02] W: Authorization needed for 4 of 4 connections:
[10:15:02] W:   1. granolamcp: no such connection. In the Scalekit dashboard, go to AgentKit → Connections → Add connection, choose Granola MCP, and set Connection Name to exactly 'granolamcp'.
[10:15:02] W:   2. hubspot: account 'you@example.com' is PENDING_AUTH. Sign in to HubSpot here (link expires in 5 minutes): https://…
[10:15:02] W:   3. gmail: account 'you@example.com' is PENDING_AUTH. Sign in to Gmail here (link expires in 5 minutes): https://…
[10:15:02] W:   4. slack: account 'you@example.com' is PENDING_AUTH. Sign in to Slack here (link expires in 5 minutes): https://…
[10:15:02] W: Finish these steps, then run again: python run_flow.py
```
When all four are ACTIVE, success shows `Created deal …` or `Found deal …`, `Draft created …` and `Posted to Slack (ts=…)` for each meeting, then `Flow complete ✓`. Any `E:` line means that step failed. Exit 2: no Granola meeting with content, or no deal synced.

## Safe first run
Gmail only creates drafts, nothing is sent. Use a HubSpot developer test account (deals get created), a test Slack channel, and fake contact emails in test meetings.

## Scalekit calls and tools
`ScalekitClient(...).actions`: `get_or_create_connected_account`, `get_authorization_link`, `execute_tool(tool_name, identifier, connection_name, tool_input)`. Tools: `granolamcp_list_meetings`, `granolamcp_get_meeting_transcript`, `granolamcp_query_granola_meetings`, `hubspot_deals_search`, `hubspot_deal_create`, `hubspot_deal_update`, `gmail_create_draft`, `slack_send_rich_message`.

## How to adapt
- Swap an app: add a module in `connectors/`, its Connection Name in `settings.py`, and a row in `run_flow.py`'s `connections`. Tool names: https://docs.scalekit.com/agentkit/connectors.md
- Extraction: set `OPENROUTER_API_KEY`, or edit `extraction.py`. Schedule: run it from cron; it exits 3 rather than waiting for authorization.

## Gotchas
- Gmail stays PENDING_AUTH forever if its connection has no Google Client ID and secret.
- Granola returns notes from the workspace selected in the Granola app, and meetings must be recorded live (desktop or mobile app).
- HubSpot: choose the test account in HubSpot's account chooser; only default-pipeline stage IDs work. A found deal's stage only moves forward, and a closed deal is never changed. [Test accounts](https://developers.hubspot.com/docs/getting-started/account-types)
- An expired token shows as an account that isn't ACTIVE: run again for a fresh link.
