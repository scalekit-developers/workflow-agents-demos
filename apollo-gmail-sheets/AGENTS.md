# AGENTS.md: Outbound prospecting agent (apollo-gmail-sheets)

Python agent: searches Apollo for prospects that match an ideal customer profile, drafts personalised Gmail outreach, and logs each prospect to Google Sheets. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after authstack #76: the template's three-step "How to run this example", word for word>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `apollo` (or `APOLLO_CONNECTION_NAME`) | Apollo | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `gmail` (or `GMAIL_CONNECTION_NAME`) | Gmail | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `googlesheets` (or `SHEETS_CONNECTION_NAME`) | Google Sheets | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `APOLLO_USER`, `GMAIL_USER`, `SHEETS_USER` | Any stable ID the developer picks, often their email address | yes |
| `APOLLO_CONNECTION_NAME`, `GMAIL_CONNECTION_NAME`, `SHEETS_CONNECTION_NAME` | The Connection Names above, if the developer named them differently | no |
| `SHEETS_ID` | The ID in the Sheet URL: `docs.google.com/spreadsheets/d/<SHEETS_ID>/edit` | yes |
| `SHEETS_RANGE` | Tab and columns to append to (sample `Sheet1!A:H`) | no |
| `ICP_TITLES`, `ICP_INDUSTRIES`, `ICP_EMP_MIN`, `ICP_EMP_MAX`, `PROSPECT_LIMIT` | The ideal customer profile and how many prospects per run | no |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | openrouter.ai. Unset, the emails come from a template | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 run_flow.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
