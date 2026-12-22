# Incident Response Agent

**PagerDuty -> Jira -> Slack -> Confluence**

An agent that runs on behalf of an on-call engineer: given a detected alert, triggers a PagerDuty page to on-call, opens a Jira incident ticket with severity and context, posts to the on-call Slack channel with the Jira link, and creates a Confluence postmortem doc from a template.

All four services are connected through [Scalekit](https://scalekit.com) using a single `actions.execute_tool()` interface. No token management, no OAuth refresh logic, no credential storage in your code.

## Status

All five steps run end-to-end against live PagerDuty, Jira, Confluence, and Slack workspaces: a page is triggered, a ticket is opened and cross-linked to it, an on-call channel is notified, and a postmortem doc is created from a template. Re-running with the same `--incident-key` is a safe no-op -- nothing is re-paged, re-ticketed, or re-notified.

Every step but Confluence is required for a successful run; a Confluence failure (most commonly an unresolved `CONFLUENCE_SPACE_ID`, see Prerequisites) is logged as a warning and does not fail the run, since the page, ticket, and notification are already real and actionable on their own.

## What It Does

For one detected alert, the agent runs a five-step pipeline:

| Step | Action | Tool |
|------|--------|------|
| 0 | Authorize PagerDuty + Jira + Confluence + Slack | `get_or_create_connected_account` (per connector) |
| 1 | Trigger a PagerDuty page to on-call | `pagerduty_incident_create` |
| 2 | Open a Jira incident ticket with severity and context | `jira_issue_create` |
| 3 | Post to the on-call Slack channel with the Jira link | `slackmcp_slack_send_message` |
| 4 | Create a Confluence postmortem doc from a template | `confluence_page_create` |

**Example:** *"Page on-call and open an incident for the API latency spike in prod"* -> a PagerDuty incident is triggered against the configured service, a Jira ticket is opened with severity and a link back to the PagerDuty incident, the on-call Slack channel is notified with both links, and a Confluence postmortem doc is created from a fixed template with the incident details pre-filled.

## Architecture

```mermaid
graph TB
    subgraph External["External APIs"]
        PD["PagerDuty API<br/>(incidents, services)<br/>REQUIRES SEPARATE AUTHORIZATION"]
        JIRA["Jira API<br/>(incident ticket)<br/>REQUIRES SEPARATE AUTHORIZATION"]
        CONF["Confluence API<br/>(postmortem doc)<br/>REQUIRES SEPARATE AUTHORIZATION"]
        SLACK["Slack API<br/>(SlackMCP -- on-call notify)<br/>REQUIRES SEPARATE AUTHORIZATION"]
    end

    subgraph Scalekit["Scalekit"]
        OAUTH["OAuth Token Vault"]
        TOOLS["Tool Executor<br/>actions.execute_tool()"]
    end

    subgraph Core["Agent Core"]
        CONFIG["config.py<br/>Validation"]
        LOGGING["logging_config.py<br/>Structured Logging"]
        STATE["state.py<br/>Incident-key<br/>Idempotency Ledger"]
    end

    subgraph Pipeline["Incident Response Pipeline"]
        RESOLVE["0.5 Resolve PagerDuty<br/>service + Slack channel"]
        PAGE["1. Trigger PagerDuty<br/>page to on-call"]
        TICKET["2. Open Jira<br/>incident ticket"]
        NOTIFY["3. Notify on-call<br/>Slack channel"]
        DOC["4. Create Confluence<br/>postmortem doc"]
    end

    RESOLVE --> PAGE
    PD -.->|Via Scalekit, separate auth| PAGE
    PAGE --> TICKET
    JIRA -.->|Via Scalekit| TICKET
    STATE -.->|reads/writes incident_key,<br/>guards against re-paging| PAGE
    TICKET --> NOTIFY
    SLACK -.->|Via Scalekit| NOTIFY
    NOTIFY --> DOC
    CONF -.->|Via Scalekit| DOC

    Scalekit --> Pipeline
    Core --> Pipeline
    Pipeline --> Output["Exit Code"]
```

## Prerequisites

- Python 3.11+
- A [Scalekit](https://scalekit.com) account (free tier works)
- **A PagerDuty account with a PagerDuty connection set up in your Scalekit dashboard.** To connect:
  1. In the Scalekit dashboard, add a PagerDuty connection under AgentKit > Connections.
  2. Complete PagerDuty's OAuth flow.
  3. Name the connection `pagerduty` (or set `PAGERDUTY_CONNECTOR` in `.env` to the name you gave it).
  4. Note the exact service name (or ID) you want incidents created against -- set `PAGERDUTY_SERVICE_NAME` or `PAGERDUTY_SERVICE_ID`.
- **A Jira account with a Jira connection set up in your Scalekit dashboard.** Scalekit's catalog has three separate Jira-related connectors (`JIRA`, `JIRASERVICEMANAGEMENT`, `ATLASSIANMCP`) -- this agent uses the plain `JIRA` REST connector. Name the connection `jira` (or set `JIRA_CONNECTOR` to the name you gave it). Set `JIRA_PROJECT_KEY` to the project incidents should be filed under, and confirm `JIRA_ISSUE_TYPE` is a valid issue type name for that specific project -- issue type names vary per project, so check with `jira_issue_create_meta_issue_types_list` rather than assuming "Bug" exists everywhere.
- **A Confluence account with a Confluence connection set up in your Scalekit dashboard.** Uses the plain `CONFLUENCE` REST connector (not `ATLASSIANMCP`); name the connection `confluence` (or set `CONFLUENCE_CONNECTOR`). Set `CONFLUENCE_SPACE_ID` to the numeric space ID postmortems should be created under -- not the space key (e.g. `SD`) and not your site's cloud ID (a UUID); Confluence's API rejects both with `"Provided value {...} for 'id' is not the correct type. Expected type is long"`. To find the numeric ID: open the space in your browser (its URL looks like `https://yoursite.atlassian.net/wiki/spaces/<KEY>/overview?homepageId=<PAGE_ID>`), then call `confluence_page_get(id=<PAGE_ID>)` -- the response's `spaceId` field is what `confluence_page_create` needs.
- **A Slack workspace with an MCP-variant Slack connection (Slack MCP).** Name it `slackmcp` (or set `SLACK_CONNECTOR`). Complete the OAuth flow with `chat:write` scope. Set `SLACK_CHANNEL` to the on-call channel's name or ID.

## Connector Notes

A few things about Jira and Confluence that aren't obvious from their docs and matter for setup:

**Jira has three connectors in Scalekit's catalog** -- `JIRA` (plain REST, general issue tracking), `JIRASERVICEMANAGEMENT` (customer requests and service desks, a different product), and `ATLASSIANMCP` (a unified MCP server covering Jira, Confluence, and Compass together). This agent uses the plain `JIRA` connector: it's the most direct match for "create an incident ticket," and unlike `ATLASSIANMCP` it doesn't require resolving a separate `cloudId` for every call.

**Confluence's plain REST connector has no spaces-list tool.** `confluence_page_create` requires a numeric `spaceId`, and there's no catalog tool that resolves one from a human-readable space key (only `ATLASSIANMCP`'s `atlassianmcp_getconfluencespaces` does, and this agent doesn't use that connector). See [Prerequisites](#prerequisites) for how to find your space's numeric ID.

**Jira ticket creation doesn't return a browsable URL.** The `self` field on a created issue only ever contains the API's cloud UUID (`https://api.atlassian.com/ex/jira/{cloud_id}/...`) -- Jira's real browse URL needs your site's subdomain, which no tool exposes. This agent never guesses at a URL from the UUID (a wrong guess is a broken link, which is worse than no link). By default, tickets are referenced by key alone (e.g. `ECS-18`) everywhere they're mentioned; set `JIRA_SITE_URL` to get clickable links in Slack, the PagerDuty note, and the Confluence doc instead.

| Tool | Method/Path | Notes |
|------|--------------|-------|
| `pagerduty_incident_create` | `POST /incidents` | Requires `title`, `service_id`, `from_email`. `incident_key`, if set, is PagerDuty's own server-side deduplication key -- this agent relies on it for idempotency at the source, not only its local state file. |
| `pagerduty_services_list` | `GET /services` | Resolves `PAGERDUTY_SERVICE_NAME` to the `service_id` the create tool requires. |
| `pagerduty_incident_note_create` | `POST /incidents/{id}/notes` | Posts the Jira ticket link back onto the PagerDuty incident. Non-fatal if it fails -- the incident and ticket already exist regardless. |
| `jira_issue_create` | `POST /ex/jira/{cloud_id}/rest/api/3/issue` | Requires `project_key`, `summary`, `issue_type`. `issue_type` and `priority_name` are project-specific names, not IDs -- an invalid name fails at Jira's own API with a message this agent surfaces as-is. |
| `confluence_page_create` | `POST /wiki/api/v2/pages` | Requires numeric `spaceId` and `title`. `body_representation` and `body_value` must both be provided together (this agent always uses `storage` format) or both omitted. |
| `slackmcp_slack_search_channels` | (MCP) | Resolves `SLACK_CHANNEL` from a bare name to a channel ID. Returns a markdown text block, not structured JSON -- the channel ID is parsed out of each result's `Permalink` URL. Requires an exact name match; there's no fuzzy fallback, since notifying the wrong channel is worse than failing to resolve one. |
| `slackmcp_slack_send_message` | (MCP) | `channel_id=`/`message=`, not `channel`/`text`. |

All PagerDuty/Jira/Confluence tools are plain REST (OAuth). Slack's `SLACKMCP` connector wraps responses in an MCP envelope (`{"content": [{"type": "text", "text": "<json>"}]}`), unwrapped by `_unwrap_mcp_envelope()` in `connectors.py`.

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Fill in your credentials. See `.env.example` for all available options.

### 3. Set up Scalekit connectors

In the [Scalekit dashboard](https://scalekit.com), add four connections under AgentKit > Connections: **PagerDuty**, **Jira** (the plain REST connector, not JiraServiceManagement or AtlassianMCP), **Confluence** (the plain REST connector, not AtlassianMCP), and an MCP-variant **Slack** connection.

**Connection Names:** name the connections `pagerduty`, `jira`, `confluence` and `slackmcp`, the connectors' own names on docs.scalekit.com. If you name one differently, set its `*_CONNECTOR` variable in `.env` to that name: the Step 0 auth check and every `execute_tool()` call use it.

### 4. Point the agent at your real data

- `ONCALL_EMAIL`: the on-call engineer this run is on behalf of (required by PagerDuty on every write)
- `PAGERDUTY_SERVICE_ID` or `PAGERDUTY_SERVICE_NAME`: which PagerDuty service to page
- `JIRA_PROJECT_KEY` / `JIRA_ISSUE_TYPE`: where the incident ticket is filed
- `CONFLUENCE_SPACE_ID`: the numeric space the postmortem doc is created under
- `SLACK_CHANNEL`: the on-call channel to notify

### 5. Run

```bash
python run_flow.py --title "API latency spike in prod" --severity high --description "p99 latency crossed 2s starting 09:14 UTC"
```

## Usage

```bash
python run_flow.py --title "TITLE" [--severity critical|high|medium|low] [--description TEXT] [--incident-key KEY]
```

- `--title` (required): short incident title, used as the PagerDuty page title and Jira summary.
- `--severity` (default `high`): mapped to PagerDuty urgency (`critical`/`high` -> `high`, `medium`/`low` -> `low`) and Jira priority (`critical` -> Highest, `high` -> High, `medium` -> Medium, `low` -> Low).
- `--description`: additional context included in the PagerDuty incident body, Jira description, and Confluence postmortem summary.
- `--incident-key`: a deduplication key from your alert source (e.g. an alertmanager fingerprint). Defaults to `--title` if not given -- provide a real one whenever your alert source has one, since two unrelated alerts that happen to share a title would otherwise be deduplicated against each other.

This agent does not itself poll or subscribe to any monitoring/alerting system -- "alert detection" is the caller's responsibility (an alertmanager/Datadog webhook handler, a Slack slash command, or an on-call engineer invoking this directly). Wire it up behind whichever alert source you use by invoking `run_flow.py` with the alert's title, severity, and a stable incident key.

```bash
# from an alertmanager webhook handler, for example:
python run_flow.py --title "$ALERT_NAME" --severity "$ALERT_SEVERITY" \
  --description "$ALERT_SUMMARY" --incident-key "$ALERT_FINGERPRINT"
```

## Idempotency

Re-running this agent with the same `--incident-key` does not page on-call twice, open a second Jira ticket, or send a duplicate Slack notification. This is enforced two ways:

1. **PagerDuty's own server-side deduplication**: `--incident-key` is passed directly as `pagerduty_incident_create`'s `incident_key` parameter, so even if this agent's local state were ever lost, a retried run still cannot cause PagerDuty itself to open a second page for the same key.
2. **`state/handled_incidents.json`**: a local ledger keyed by a hash of `--incident-key`, recording the full outcome (PagerDuty incident ID, Jira ticket key, Confluence page ID) of a completed run, and a `"partial"` marker if a run paged on-call but failed before finishing later steps -- so a retry after a partial failure resumes by reporting the specific failure rather than re-paging.

```bash
rm -f state/handled_incidents.json   # reset, e.g. to force re-handling for testing
```

## Configuration

Environment variables (set in `.env`):

| Variable | Default | Notes |
|----------|---------|-------|
| `SCALEKIT_ENVIRONMENT_URL` | - | Required: your Scalekit workspace URL |
| `SCALEKIT_CLIENT_ID` | - | Required: Scalekit client ID |
| `SCALEKIT_CLIENT_SECRET` | - | Required: Scalekit client secret |
| `PAGERDUTY_USER` | - | Required: identity used to authorize PagerDuty |
| `JIRA_USER` | - | Required: identity used to authorize Jira |
| `CONFLUENCE_USER` | - | Required: identity used to authorize Confluence |
| `SLACK_USER` | - | Required: identity used to authorize Slack |
| `PAGERDUTY_CONNECTOR` | `pagerduty` | Connection Name from the Scalekit dashboard |
| `JIRA_CONNECTOR` | `jira` | Connection Name; must be the plain Jira REST connector |
| `CONFLUENCE_CONNECTOR` | `confluence` | Connection Name; must be the plain Confluence REST connector |
| `SLACK_CONNECTOR` | `slackmcp` | Connection Name; must be an MCP-variant Slack connection |
| `ONCALL_EMAIL` | - | Required: on-call engineer this run is on behalf of |
| `PAGERDUTY_SERVICE_ID` | (empty) | PagerDuty service ID; takes priority over `PAGERDUTY_SERVICE_NAME` if both are set |
| `PAGERDUTY_SERVICE_NAME` | (empty) | PagerDuty service name to resolve to an ID at startup; one of `PAGERDUTY_SERVICE_ID`/`PAGERDUTY_SERVICE_NAME` is required |
| `JIRA_PROJECT_KEY` | - | Required: Jira project the incident ticket is created under |
| `JIRA_ISSUE_TYPE` | `Bug` | Issue type name; must be valid for `JIRA_PROJECT_KEY`'s project |
| `JIRA_SITE_URL` | (empty) | Optional: your Jira site URL (e.g. `https://yourteam.atlassian.net`), used to build a clickable ticket link. Left blank, tickets are referenced by key alone (e.g. `ECS-18`) -- see [Connector Notes](#connector-notes) for why this can't be discovered automatically |
| `CONFLUENCE_SPACE_ID` | - | Required: numeric Confluence space ID (not the space key) |
| `CONFLUENCE_PARENT_PAGE_ID` | (empty) | Optional: parent page ID to nest the postmortem doc under |
| `SLACK_CHANNEL` | - | Required: on-call channel name or ID to notify |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |

## Exit Codes

| Code | Meaning | Use Case |
|------|---------|----------|
| `0` | Success | Incident triggered, ticketed, and notified (Confluence doc creation failing alone still exits 0, with a warning -- see Error Handling below) |
| `1` | Error | Config missing, a connector not authorized, PagerDuty service or Slack channel could not be resolved, PagerDuty paging failed, or Jira ticket creation failed after PagerDuty already paged |
| `130` | Interrupted | Graceful shutdown via Ctrl+C or SIGTERM |

## Monitoring

### Logging

Structured logs with timestamps, levels, and auto-redacted secrets:

```bash
python run_flow.py --title "..."                    # all logs
LOG_LEVEL=ERROR python run_flow.py --title "..."     # errors only
LOG_LEVEL=DEBUG python run_flow.py --title "..."     # verbose
```

Log levels:
- `DEBUG`: detailed execution flow, Scalekit client initialization
- `INFO`: key milestones, connector auth status, each step's outcome, final summary
- `WARNING`: auth issues, non-fatal step failures (PagerDuty note, Slack notify, Confluence doc)
- `ERROR`: unrecoverable failures, missing config, a required connector unreachable

Every successful run ends with a summary line:

```text
[SUMMARY] PagerDuty #482 triggered, Jira OPS-1183 opened, Slack notified, Confluence created
```

### State

`state/handled_incidents.json` stores one entry per `sha256(incident_key)`, recording either the full outcome of a completed run or a `"partial"` marker noting which step failed. See `state.py`'s module docstring for the full design rationale (why this is a per-incident-key ledger rather than a content fingerprint, and how it composes with PagerDuty's own native deduplication).

```bash
rm -f state/handled_incidents.json   # reset, e.g. to force re-handling for testing
```

## Error Handling & Edge Cases

- **A connector unauthorized or unreachable at Step 0**: unlike a digest-style agent where one connector can degrade gracefully, every step here depends on its connector being ACTIVE -- the agent reports which connector(s) failed and exits `1` immediately, without attempting to page on-call with an incomplete toolset.
- **`PAGERDUTY_SERVICE_NAME` matches zero or more than one service**: Step 0.5 fails with a specific message before any incident is created, rather than paging an ambiguous or wrong service.
- **`SLACK_CHANNEL` cannot be resolved to a channel ID**: Step 0.5 fails before any incident is created -- silently skipping the on-call notification is not an acceptable degradation the way skipping one rep's DM is in a digest agent.
- **Jira ticket creation fails after PagerDuty has already paged on-call**: the local state ledger records a `"partial"` outcome keyed by the incident key before the error is raised, so a retry with the same `--incident-key` does not trigger a second PagerDuty page while the operator fixes the underlying Jira config issue (invalid project key or issue type name) and re-runs.
- **Posting the Jira link back onto the PagerDuty incident fails**: logged as a warning, not fatal -- the incident and ticket both already exist regardless of whether this cross-link succeeds.
- **Slack notification fails**: logged as a warning, not fatal -- PagerDuty and Jira are already real and actionable without it. The run still exits `0`.
- **Confluence postmortem creation fails**: logged as a warning, not fatal, and the run still exits `0` -- a missing postmortem doc does not undo an already-triggered page and already-open ticket, and a PMM/on-call lead can create it manually from the same template context logged in the warning.
- **Re-running with the same `--incident-key` after a fully completed prior run**: `run_incident_response()` returns the prior run's recorded outcome immediately, without re-paging, re-ticketing, or re-notifying.
- **`--title`/`--description` containing HTML-special characters (`<`, `>`, `&`, quotes)**: Confluence's postmortem body is real XHTML (`storage` format), so this caller-supplied free text is HTML-escaped (`html.escape()`) before being embedded, rather than trusted as-is -- an alert summary containing e.g. a raw `<script>`-looking string cannot break the page's markup or inject unintended content.
- **Ctrl+C / SIGTERM before PagerDuty has been paged**: the run stops cleanly with no incident created, exit `130`. **After** PagerDuty has been paged but before later steps finish, a shutdown request is logged but the in-flight step is allowed to complete (an interrupted mid-page/mid-ticket write is worse than a few extra seconds of shutdown latency), then the process exits.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: scalekit` | Run `pip install -r requirements.txt` |
| `Missing required config: ...` | Run `cp .env.example .env` and fill in your values |
| `One or more connectors are not authorized` | Connect the named provider(s) in the Scalekit dashboard; this agent requires all four ACTIVE before running, unlike a digest agent that can degrade gracefully |
| `No PagerDuty service found named '...'` | Confirm `PAGERDUTY_SERVICE_NAME` is the exact service name in your PagerDuty dashboard, or set `PAGERDUTY_SERVICE_ID` directly |
| `Multiple PagerDuty services named '...' found` | Set `PAGERDUTY_SERVICE_ID` directly to disambiguate |
| `Slack channel '...' was not found` | Confirm `SLACK_CHANNEL` is an exact channel name or a valid channel ID, and that the connected Slack account can see it |
| `PagerDuty incident #N was triggered, but creating the Jira ticket failed` | Confirm `JIRA_PROJECT_KEY` and `JIRA_ISSUE_TYPE` are valid for that project (run `jira_issue_create_meta_issue_types_list`), then re-run with the same `--incident-key` -- PagerDuty will not be re-paged |
| `multiple connected accounts found for identifier` | Set the exact `*_CONNECTOR` env var for that provider; the same identifier is connected to more than one connection of that type in your workspace |
| `Confluence postmortem creation failed ... "Could not create content with type page"` (logged as a warning, run still exits 0) | `CONFLUENCE_SPACE_ID` isn't a valid numeric space ID. See [Prerequisites](#prerequisites) for how to find it: open the space's homepage in your browser, note the `homepageId` query param in the URL, then call `confluence_page_get(id=<homepageId>)` and read its `spaceId` field |
| Same incident paged twice | Should not happen -- if it does, check `state/handled_incidents.json` is writable and not being reset between runs, and confirm `--incident-key` is stable across retries |
