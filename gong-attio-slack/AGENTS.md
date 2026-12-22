# AGENTS.md: Deal intelligence agent (gong-attio-slack)

Python agent: fetches yesterday's Gong calls, looks up each deal in Attio, scores deal risk, and DMs a risk report on Slack. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `gong` | Gong | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `attio` | Attio | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slack` | Slack | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `GONG_USER`, `ATTIO_USER`, `SLACK_USER` | Any stable ID the developer picks, often their email address | yes |
| `GONG_CONNECTOR`, `ATTIO_CONNECTOR`, `SLACK_CONNECTOR` | The Connection Names above (samples `gong`, `attio`, `slack`) | no |
| `SLACK_DM_USER` | Slack member ID of the person who gets the report (`U0…`) | yes |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | openrouter.ai. Unset, a rule-based analyzer scores the calls | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 run_flow.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
