# xray-cli Command Reference

Complete reference for all commands, flags, and options.

## Table of Contents

- [Global Flags](#global-flags)
- [execution](#execution)
- [test](#test)
- [run](#run)
- [results](#results)
- [precondition](#precondition)
- [test-set](#test-set)
- [test-plan](#test-plan)
- [folder](#folder)
- [graphql](#graphql)
- [Configuration](#configuration)

---

## Global Flags

These flags can be placed anywhere in the command line.

| Flag | Short | Argument | Description |
|------|-------|----------|-------------|
| `--version` | | none | Print version and exit |
| `--config` | | PATH | Path to config file (default: auto-discover `.xray-cli.ini`) |
| `--json` | | none | Output JSON instead of human-readable text |
| `--verbose` | `-v` | none | Enable debug logging to stderr |
| `--quiet` | `-q` | none | Suppress all non-error output |
| `--timeout` | | SECONDS | HTTP request timeout (default: 30) |

---

## execution

### `xray execution list`

List test executions.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--jql` | no | none | JQL filter string |
| `--limit` | no | 50 | Results per page (1-100) |
| `--start` | no | 0 | Pagination offset |

**Example:**
```bash
xray execution list --jql "project = OTR AND status = 'In Progress'" --limit 10 --json
```

### `xray execution create`

Create a new test execution.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--project` | yes | - | Jira project key (e.g., OTR) |
| `--summary` | yes | - | Summary text for the execution |
| `--test` | no | none | Test issue key to include (repeatable) |

**Example:**
```bash
xray execution create --project OTR --summary "Smoke test v3.2" --test OTR-100 --test OTR-101
```

---

## test

### `xray test get <issue_key>`

Fetch a single test by its Jira issue key.

| Argument | Required | Description |
|----------|----------|-------------|
| `issue_key` | yes | Jira issue key (e.g., OTR-1065) |

**Output fields:** issueId, issue_key, summary, status, priority, labels, test_type, test_kind, gherkin, steps (each with: id, action, data, result).

**Example:**
```bash
xray test get OTR-1065 --json
```

### `xray test list`

List tests.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--jql` | no | none | JQL filter string |
| `--limit` | no | 50 | Results per page (1-100) |
| `--start` | no | 0 | Pagination offset |

**Example:**
```bash
xray test list --jql "project = OTR AND labels = regression" --limit 20 --json
```

---

## run

### `xray run list`

List test runs with optional filters.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--test` | no | none | Filter by test issue key (repeatable) |
| `--execution` | no | none | Filter by execution issue key (repeatable) |
| `--status` | no | none | Filter by status name (e.g., PASS, FAIL) |
| `--failed-only` | no | false | Show only FAIL/FAILED/FAILING/ABORTED/TODO runs |
| `--limit` | no | 50 | Results per page (1-100) |
| `--start` | no | 0 | Pagination offset |

**Output fields per run:** run_id, status, status_color, status_description, test_issueId, test_key, test_summary, execution_issueId, execution_key.

**Examples:**
```bash
# All runs in an execution
xray run list --execution OTR-1168 --json

# Runs for specific tests
xray run list --test OTR-100 --test OTR-101 --json

# Only failures
xray run list --execution OTR-1168 --failed-only --json

# Filter by specific status
xray run list --execution OTR-1168 --status PASS --json
```

### `xray run update-status <run_id> <status>`

Update the status of a test run.

| Argument | Required | Description |
|----------|----------|-------------|
| `run_id` | yes | The test run ID (from `run list` output) |
| `status` | yes | New status: PASS, FAIL, TODO, EXECUTING, ABORTED |

**Example:**
```bash
xray run update-status abc123 PASS
```

### `xray run add-evidence <run_id> <file>`

Attach an evidence file to a test run.

| Argument | Required | Description |
|----------|----------|-------------|
| `run_id` | yes | The test run ID |
| `file` | yes | Path to evidence file (screenshot, log, etc.) |

**Example:**
```bash
xray run add-evidence abc123 ./screenshots/login-test.png
```

---

## results

### `xray results import xray-json <file>`

Import test results in Xray JSON format via REST API.

| Argument/Option | Required | Description |
|-----------------|----------|-------------|
| `file` | yes | Path to the JSON results file |
| `--project` | no | Target project key |
| `--execution` | no | Existing execution key to import into |

### `xray results import junit <file>`

Import test results in JUnit XML format via REST API.

| Argument/Option | Required | Description |
|-----------------|----------|-------------|
| `file` | yes | Path to the XML results file |
| `--project` | no | Target project key |
| `--execution` | no | Existing execution key to import into |

---

## precondition

### `xray precondition list`

List preconditions.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--jql` | no | none | JQL filter string |
| `--limit` | no | 50 | Results per page (1-100) |
| `--start` | no | 0 | Pagination offset |

---

## test-set

### `xray test-set list`

List test sets.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--jql` | no | none | JQL filter string |
| `--limit` | no | 50 | Results per page (1-100) |
| `--start` | no | 0 | Pagination offset |

---

## test-plan

### `xray test-plan list`

List test plans.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--jql` | no | none | JQL filter string |
| `--limit` | no | 50 | Results per page (1-100) |
| `--start` | no | 0 | Pagination offset |

---

## folder

### `xray folder list`

List folders in a project's test repository.

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--project` | yes | - | Jira project key |
| `--path` | no | `/` | Folder path to list children of |
| `--limit` | no | 50 | Results per page (1-100) |
| `--start` | no | 0 | Pagination offset |

**Example:**
```bash
xray folder list --project OTR --path /Regression --json
```

---

## graphql

### `xray graphql [query] [--file PATH] [--variables JSON]`

Execute a raw GraphQL query against the Xray Cloud API.

| Argument/Option | Required | Description |
|-----------------|----------|-------------|
| `query` | no* | GraphQL query string, or `-` to read from stdin |
| `--file` / `-f` | no* | Read the GraphQL query from a file |
| `--variables` | no | JSON string of query variables |

*One of `query`, `--file`, or `-` (stdin) is required.

**Examples:**
```bash
# Inline query
xray graphql '{ getTests(limit: 5) { total results { issueId } } }' --json

# With variables
xray graphql 'query($jql: String) { getTests(jql: $jql, limit: 10) { total } }' \
  --variables '{"jql": "project = OTR"}' --json

# From file
xray graphql --file my-query.graphql --variables '{"limit": 5}' --json

# From stdin
echo '{ getTests(limit: 5) { total } }' | xray graphql - --json
```

---

## Configuration

### Config file format

Create `.xray-cli.ini` in the working directory or home directory:

```ini
[xray]
client_id = YOUR_CLIENT_ID
client_secret = YOUR_CLIENT_SECRET

[defaults]
project_key = OTR
output = text          # or "json"
timeout_seconds = 30
page_limit = 50
```

### Environment variables

| Variable | Description |
|----------|-------------|
| `XRAY_CLIENT_ID` | API client ID (required) |
| `XRAY_CLIENT_SECRET` | API client secret (required) |
| `XRAY_AUTH_URL` | Override auth endpoint |
| `XRAY_GRAPHQL_URL` | Override GraphQL endpoint |
| `XRAY_IMPORT_BASE_URL` | Override import endpoint |
| `XRAY_PROJECT_KEY` | Default project key |
| `XRAY_OUTPUT` | Default output format (text/json) |
| `XRAY_TIMEOUT` | Default timeout in seconds |
| `XRAY_PAGE_LIMIT` | Default page limit (1-100) |

### Precedence (highest wins)

1. CLI flags (`--json`, `--timeout`)
2. Environment variables (`XRAY_*`)
3. Config file (`.xray-cli.ini`)
4. Built-in defaults
