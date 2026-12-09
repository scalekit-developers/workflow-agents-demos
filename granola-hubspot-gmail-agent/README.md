# CRM AI agent: Granola → HubSpot → Gmail → Slack

After a sales call, this Python agent reads your recent Granola meeting notes, creates or updates the HubSpot deal, drafts a Gmail follow-up (a draft, never sent), and posts a summary to Slack. Scalekit handles OAuth for all four apps, so the code never stores a token.

**Apps:** Granola, HubSpot, Gmail, Slack · **Scalekit:** connections and connected accounts, `execute_tool`

## Run it with your agent

Paste this into your coding agent (Claude Code, Codex, Cursor…). It clones the repo if you haven't:

```text
Run the Scalekit example at https://github.com/scalekit-developers/workflow-agents-demos/tree/main/granola-hubspot-gmail-agent.
If the current folder isn't this example in a clone of that repo, run
`git clone https://github.com/scalekit-developers/workflow-agents-demos.git` and `cd workflow-agents-demos/granola-hubspot-gmail-agent`.
Then install Scalekit's setup skill there with
`npx skills add scalekit-inc/authstack --skill setup-agentkit`,
and follow "How to run this example" in that folder's AGENTS.md.
```

Your agent asks you to paste your Scalekit API credentials into `.env` yourself, so they never pass through the chat.

**Expected result:** the first run stops with exit code 3 and lists what to set up: create any missing Scalekit connection, and open one authorization link per app. Once all four accounts are ACTIVE, the run logs `Created deal …` (or `Found deal …`), `Draft created …` and `Posted to Slack …` for each meeting, then `Flow complete ✓`. You'll see the deal in HubSpot, the draft in your Gmail Drafts folder, and the summary in your Slack channel.

Your agent reads [`AGENTS.md`](AGENTS.md) for the connections, env vars, expected output, safe-first-run rules and gotchas.

## Prerequisites

- Python 3.11+ and a Scalekit account
- Granola account with at least one recorded meeting in the last 30 days. The free plan works and sees the last 30 days; transcripts need a paid plan, so on the free plan the agent reads meeting notes instead
- HubSpot account; a [developer test account](https://developers.hubspot.com/docs/getting-started/account-types) is safest, since the run creates deals
- Gmail account plus your own Google OAuth client (Scalekit has no shared Gmail app)
- Slack workspace with a test channel

## Run it yourself

Clone the repo:

```bash
git clone https://github.com/scalekit-developers/workflow-agents-demos.git
cd workflow-agents-demos/granola-hubspot-gmail-agent
```

1. In the Scalekit dashboard, open **AgentKit → Connections** and create `granolamcp`, `hubspot`, `gmail` and `slack`. The names must match exactly; only Slack's can be changed, with `SLACK_CONNECTOR`.
2. `cp .env.example .env` and fill it in, including the three Scalekit API credentials. Each variable has a one-line comment.
3. Install and run:

   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   python run_flow.py
   ```

4. In a terminal, the run prints a link for each account that isn't authorized yet, waits for Enter, and checks again. Without a terminal it prints the links and exits with code 3.

## How it works

| Step | What happens | Scalekit tool |
|---|---|---|
| 0 | Check that each connection has an ACTIVE connected account; print steps and links if not | `get_or_create_connected_account`, `get_authorization_link` |
| 1 | List recent meetings and fetch the transcript, falling back to a notes query | `granolamcp_list_meetings`, `granolamcp_get_meeting_transcript`, `granolamcp_query_granola_meetings` |
| 2 | Extract company, stage, amount and action items (OpenRouter LLM if `OPENROUTER_API_KEY` is set, otherwise rules), then find the deal and move its stage forward (never back), or create it | `hubspot_deals_search`, `hubspot_deal_create`, `hubspot_deal_update` |
| 3 | Create a follow-up draft | `gmail_create_draft` |
| 4 | Post a summary | `slack_send_rich_message` |

Exit codes: `0` done, `1` error, `2` no meetings with content or no deal synced, `3` setup or authorization needed, `130` interrupted.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Missing required env vars` | Fill in every required variable in `.env` (see `.env.example`) |
| `no such connection` | Create the connection with exactly that Connection Name |
| An account stays `PENDING_AUTH` | Open a fresh link within 5 minutes. For Gmail, add your Google Client ID and secret to the connection first |
| `No meetings found in Granola` | Record a meeting in the Granola desktop or mobile app; check the active workspace |
| `Slack refused the post: not_in_channel` | Invite the app to the channel, or post as a user who is a member |
| `Slack refused the post: missing_scope` | Add `chat:write` to the Slack connection and authorize again |

## Files

`run_flow.py` (pipeline) · `auth.py` (authorization check) · `settings.py` (env vars, Connection Names) · `extraction.py` (LLM and rule-based parsing) · `connectors/` (one module per app) · `logging_config.py`

SDK: `scalekit-sdk-python` 2.26+
