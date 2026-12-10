# AGENTS.md: New hire provisioning agent (new-hire-provisioning-agent)

Python agent: creates a new hire's employee record in Deel (or picks up hires already in Deel's onboarding tracker), provisions their Google Workspace account, creates their onboarding page in Notion, and posts a welcome message to a Slack channel. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after #76>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `deelmcp` (or `DEEL_CONNECTOR`) | Deel MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `notionmcp` (or `NOTION_CONNECTOR`) | Notion MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slackmcp` (or `SLACK_CONNECTOR`) | Slack MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `googledwd` (or `GOOGLE_WORKSPACE_CONNECTOR`) | Google Workspace (DWD), optional | Optional: checked only when `GOOGLE_WORKSPACE_USER` is set; without it the Workspace step is skipped and the run continues. <<FILL: after #76: service account, scopes, Super Admin subject, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `DEEL_USER`, `NOTION_USER`, `SLACK_USER` | Any stable ID the developer picks, often their email address | yes |
| `GOOGLE_WORKSPACE_USER` | A Google Workspace Super Admin's email address, the user the service account acts as. Empty skips Google Workspace | no |
| `DEEL_CONNECTOR`, `NOTION_CONNECTOR`, `SLACK_CONNECTOR`, `GOOGLE_WORKSPACE_CONNECTOR` | The Connection Names above, if the developer named them differently | no |
| `HR_ADMIN_EMAIL` | The HR admin the run is on behalf of; a label in logs and state | yes |
| `NEW_HIRE_MODE` | `create` (make the hire in Deel from `NEW_HIRE_*`) or `scan` (pick up hires already in Deel's onboarding tracker) | no |
| `NEW_HIRE_FIRST_NAME`, `NEW_HIRE_LAST_NAME`, `NEW_HIRE_PERSONAL_EMAIL`, `NEW_HIRE_COUNTRY`, `NEW_HIRE_NATIONALITY`, `NEW_HIRE_JOB_TITLE`, `NEW_HIRE_SENIORITY`, `NEW_HIRE_START_DATE`, `NEW_HIRE_SALARY`, `NEW_HIRE_CURRENCY` | The new hire's details (create mode). Seniority matches part of a Deel seniority name; the date is YYYY-MM-DD | create mode |
| `NEW_HIRE_WORK_EMAIL`, `NEW_HIRE_STATE`, `NEW_HIRE_EMPLOYMENT_TYPE` | Work email, state or province (Deel needs it for some countries), `FULL_TIME` or `PART_TIME` | no |
| `NEW_HIRE_DRY_RUN` | `true` resolves every Deel ID and logs what would be created, with no Deel write. Keep `true` for a first run | no |
| `DEEL_LEGAL_ENTITY_ID`, `DEEL_TEAM_ID`, `DEEL_DEPARTMENT_ID` | Deel IDs; empty resolves them when the account has exactly one legal entity and team | no |
| `NOTION_PARENT_PAGE_ID` | The Notion page the onboarding pages go under, from its URL | yes |
| `NOTION_TEMPLATE_PAGE_ID` | An alias for `NOTION_PARENT_PAGE_ID`; leave empty | no |
| `SLACK_WELCOME_CHANNEL` | A channel name or ID for the welcome message (default `#general`; use a test channel) | no |
| `GOOGLE_WORKSPACE_DOMAIN` | The domain for the new hire's Workspace address. Empty skips Google Workspace | no |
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

## Gotchas
- `deelmcp_org_direct_employee_create`, the create-mode Deel write, isn't listed on the Deel MCP connector page (https://docs.scalekit.com/agentkit/connectors/deelmcp/). Deel has no tool to delete the record it creates, so keep `NEW_HIRE_DRY_RUN=true` until the dry run's resolved IDs look right.
