# AGENTS.md: Support ticket automation agent (zendesk-slack-notion-agent)

Python agent: polls Zendesk for new tickets, drafts a reply to each with Gemini, posts a digest to a Slack channel, and saves each ticket and reply to a Notion database. Scalekit holds every OAuth token. Entry point: `agent.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `zendesk` (or `ZENDESK_CONNECTION_NAME`) | Zendesk | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slack` (or `SLACK_CONNECTION_NAME`) | Slack | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `notion` (or `NOTION_CONNECTION_NAME`) | Notion | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `ZENDESK_IDENTIFIER`, `SLACK_IDENTIFIER`, `NOTION_IDENTIFIER` | Any stable ID the developer picks, often their email address | yes |
| `ZENDESK_CONNECTION_NAME`, `SLACK_CONNECTION_NAME`, `NOTION_CONNECTION_NAME` | The Connection Names above | no |
| `SLACK_SUPPORT_CHANNEL` | The Slack channel ID for the digest (`C…`) | yes |
| `NOTION_KB_DATABASE_ID` | The Notion database to save tickets to, from its URL | yes |
| `GOOGLE_API_KEY` (or `GOOGLE_ADK_API_KEY`) | aistudio.google.com → API keys | yes, one of them |
| `GOOGLE_ADK_MODEL` | Gemini model (default `gemini-2.0-flash`) | no |
| `POLL_INTERVAL` | Seconds between polls (default 60) | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 agent.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
