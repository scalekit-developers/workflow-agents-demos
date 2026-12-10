# AGENTS.md: DevOps assistant agent (devops-assistant-agent)

Python agent: polls a GitHub repository's open pull requests, creates a Linear issue for each new PR label, notifies a Slack channel, and posts a daily Slack digest of open PRs. Scalekit holds every OAuth token. Entry point: `poller.py`.

## How to run this example
<<FILL: after #76>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `github` (or `GITHUB_CONNECTION_NAME`) | GitHub | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `linear` (or `LINEAR_CONNECTION_NAME`) | Linear | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slack` (or `SLACK_CONNECTION_NAME`) | Slack | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `GITHUB_IDENTIFIER`, `LINEAR_IDENTIFIER`, `SLACK_IDENTIFIER` | Any stable ID the developer picks, often their email address | yes |
| `GITHUB_CONNECTION_NAME`, `LINEAR_CONNECTION_NAME`, `SLACK_CONNECTION_NAME` | The Connection Names above | no |
| `GITHUB_REPO_OWNER`, `GITHUB_REPO_NAME` | The repository to watch: its owner (org or username) and name | yes |
| `SLACK_DIGEST_CHANNEL_ID` | The Slack channel ID for notifications and the digest (`C…`) | yes |
| `LINEAR_TEAM_ID` | The Linear team for new issues (`linear_teams_list` gives its ID) | yes |
| `LABEL_TO_LINEAR_TEAM` | JSON map of PR label → Linear team ID (default `{}`) | no |
| `DIGEST_STALE_DAYS` | Days without activity before a PR shows as stale (default 5) | no |
| `RETRY_ATTEMPTS`, `RETRY_BACKOFF` | Retries per tool call (default 3) and first delay in seconds (default 1) | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 poller.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
