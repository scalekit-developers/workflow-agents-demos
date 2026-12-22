# AGENTS.md: Freshdesk CSAT agent (freshdesk-google-adk)

Python agent: watches resolved Freshdesk tickets and, with a Google ADK agent on Gemini, acts on each CSAT rating: thanks and closes the ticket, or reopens it. Scalekit holds every OAuth token. Entry point: `agent.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `freshdesk` (or `FRESHDESK_CONNECTION`) | Freshdesk | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `FRESHDESK_IDENTIFIER` | Any stable ID the developer picks, often their email address | yes |
| `FRESHDESK_CONNECTION` | The Connection Name above | no |
| `GOOGLE_ADK_API_KEY` (or `GOOGLE_API_KEY`) | aistudio.google.com → API keys | yes, one of them |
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
