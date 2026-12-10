# AGENTS.md: Email-to-calendar agent (gmail-gcalender-scheduling-agent)

Python agent: polls Gmail for unread scheduling requests, reads each one with Claude, books the requested time (or the next free slot) in Google Calendar, saves a confirmation draft in Gmail and marks the email read. Scalekit holds every OAuth token. Entry point: `runner.py`.

## How to run this example
<<FILL: after #76>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `gmail` | Gmail | Your own Google OAuth app: Scalekit's credentials aren't available for Gmail. Enable the Gmail API and add the app's client ID and secret on the connection ([Gmail connector setup](https://docs.scalekit.com/agentkit/connectors/gmail/)). <<FILL: after #76: scopes>> |
| `googlecalendar` | Google Calendar | Scalekit's OAuth app works, or your own ([Google Calendar connector setup](https://docs.scalekit.com/agentkit/connectors/googlecalendar/)). <<FILL: after #76: scopes>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `SCALEKIT_IDENTIFIER` | The email address whose Gmail and Calendar the agent watches | yes |
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys | yes |
| `USER_DEFAULT_TZ` | IANA timezone for slots and events (default `Asia/Kolkata`) | no |
| `WORK_START_LOCAL`, `WORK_END_LOCAL` | Working hours, `HH:MM` (default 10:00–18:00) | no |
| `DEFAULT_DURATION_MIN`, `BUFFER_MIN` | Meeting length and gap between meetings, in minutes (default 30, 10) | no |
| `POLL_INTERVAL_SECONDS` | Seconds between Gmail polls (default 60) | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 runner.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
