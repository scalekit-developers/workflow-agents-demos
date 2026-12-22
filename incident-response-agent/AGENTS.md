# AGENTS.md: Incident response agent (incident-response-agent)

Python agent: for one incident, pages on-call in PagerDuty, opens a Jira ticket, posts to an on-call Slack channel with the links, and creates a Confluence postmortem page. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after #76>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `pagerduty` (or `PAGERDUTY_CONNECTOR`) | PagerDuty | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `jira` (or `JIRA_CONNECTOR`) | Jira | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `confluence` (or `CONFLUENCE_CONNECTOR`) | Confluence | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slackmcp` (or `SLACK_CONNECTOR`) | Slack MCP | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `PAGERDUTY_USER`, `JIRA_USER`, `CONFLUENCE_USER`, `SLACK_USER` | Any stable ID the developer picks, often their email address | yes |
| `PAGERDUTY_CONNECTOR`, `JIRA_CONNECTOR`, `CONFLUENCE_CONNECTOR`, `SLACK_CONNECTOR` | The Connection Names above | no |
| `ONCALL_EMAIL` | The email of a PagerDuty user; PagerDuty records every write under it | yes |
| `PAGERDUTY_SERVICE_ID` or `PAGERDUTY_SERVICE_NAME` | The PagerDuty service to page: its ID, or its exact name (looked up at startup) | one of them |
| `JIRA_PROJECT_KEY` | The Jira project for the incident ticket, such as `OPS` | yes |
| `JIRA_ISSUE_TYPE` | An issue type that project has (default `Bug`) | no |
| `JIRA_SITE_URL` | The Jira site, such as `https://yourteam.atlassian.net`, for clickable ticket links; empty uses the key alone | no |
| `CONFLUENCE_SPACE_ID` | The numeric ID of the space for the postmortem page (not the space key) | yes |
| `CONFLUENCE_PARENT_PAGE_ID` | A page to nest the postmortem under; empty puts it at the space root | no |
| `SLACK_CHANNEL` | The on-call channel's name or ID | yes |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 run_flow.py --title "Test incident from the example" --severity low
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>

## Safe first run
The run line creates real records: a low-urgency PagerDuty incident, a Jira issue, a Slack post and a Confluence page. Point `PAGERDUTY_SERVICE_NAME` (or `PAGERDUTY_SERVICE_ID`) at a test service, `JIRA_PROJECT_KEY` at a test project, `SLACK_CHANNEL` at a test channel and `CONFLUENCE_SPACE_ID` at a test space.
