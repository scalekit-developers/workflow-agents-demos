# AGENTS.md: Engineering standup agent (engineering-context-agent)

Python agent: for each engineer, reads their open GitHub PRs, open GitLab MRs with the latest pipeline status, and in-progress Jira issues, writes a standup digest with an LLM, and sends it to their own Slack DM. Scalekit holds every OAuth token. Entry point: `run_flow.py`.

## How to run this example
<<FILL: after #76>>

## Scalekit setup (dashboard → AgentKit → Connections)
| Connection Name | App | OAuth app and what the account needs |
|---|---|---|
| `github` (or `GITHUB_CONNECTOR`) | GitHub | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `gitlab` (or `GITLAB_CONNECTOR`) | GitLab | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `jira` (or `JIRA_CONNECTOR`) | Jira | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |
| `slack` (or `SLACK_CONNECTOR`) | Slack | <<FILL: after #76: OAuth app, scopes, plan, provider docs link>> |

Names must match exactly. The run creates a connected account per identifier and prints a link for each one that isn't ACTIVE.

## Env vars (`cp .env.example .env`)
| Name | Where to get it | Required |
|---|---|---|
| `SCALEKIT_ENVIRONMENT_URL`, `SCALEKIT_CLIENT_ID`, `SCALEKIT_CLIENT_SECRET` | app.scalekit.com → Developers → Settings → API Credentials. The developer pastes these | yes |
| `ENGINEER_IDENTIFIER` | The engineer's identifier: any stable ID the developer picks, often their email address | yes (or `ENGINEERS`) |
| `ENGINEER_NAME` | The name shown in the digest | yes |
| `GITHUB_USERNAME` | The engineer's GitHub username | yes |
| `GITHUB_REPOS`, `GITHUB_ORG` | Comma-separated `owner/repo` pairs to check; or an org whose repos are listed | one of them |
| `GITLAB_PROJECT_PATH` | The GitLab project as a URL-encoded path, such as `acme-corp%2Fpayment-service` | yes |
| `GITLAB_USER_ID` | The engineer's numeric GitLab user ID (Profile → Edit profile), to keep only MRs assigned to them | no |
| `SLACK_USER_ID` | The engineer's Slack member ID (profile → three-dot menu → Copy member ID); the digest goes to that DM | yes |
| `ENGINEERS` | A one-line JSON array of engineers for several at once; empty uses the single-engineer vars above | no |
| `GITHUB_CONNECTOR`, `GITLAB_CONNECTOR`, `JIRA_CONNECTOR`, `SLACK_CONNECTOR` | The Connection Names above | no |
| `OPENROUTER_API_KEY` | openrouter.ai → Keys. The digest has no fallback without it | yes |
| `OPENROUTER_MODEL` | An OpenRouter model ID (default `anthropic/claude-3-haiku`) | no |
| `LOG_LEVEL` | DEBUG, INFO, WARNING or ERROR | no |

## Setup and run (from this folder)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 run_flow.py
```

## Expected output
<<FILL: after #76: check 3's stop lines, then the success lines>>
