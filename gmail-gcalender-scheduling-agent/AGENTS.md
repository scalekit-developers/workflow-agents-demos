# AGENTS.md: Email-to-calendar agent (gmail-gcalender-scheduling-agent)

Python agent: polls Gmail for unread scheduling requests, reads each one with Claude, books the requested time (or the next free slot) in Google Calendar, saves a confirmation draft in Gmail and marks the email read. Scalekit holds every OAuth token. Entry point: `runner.py`.

## How to run this example
<<FILL: after #76>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `gmail` | Gmail | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `googlecalendar` | Google Calendar | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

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
| `RETRY_*`, `FLASK_*`, `PORT`, `OAUTH_REDIRECT_URI`, `OPENAI_*`, `POLL_LOOKBACK_SECONDS`, `POLL_OVERLAP_SECONDS`, `POLL_EMPTY_FALLBACK_SECONDS`, `RESYNC_*` | Read only by `settings.py` and `service.py`; `runner.py` doesn't use them. Keep the samples | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 runner.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
