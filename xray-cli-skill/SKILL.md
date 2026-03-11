---
name: xray-cli
description: >
  Operate the `xray` CLI tool to manage Xray Cloud test data — fetching tests, listing executions,
  querying test runs, importing results, and updating statuses. Use this skill whenever the user
  wants to interact with Xray Cloud test management from the command line, including: retrieving
  test case details or steps, listing or creating test executions, checking test run results,
  importing JUnit or Xray JSON results, working with preconditions/test-sets/test-plans/folders,
  or any task involving the `xray` command. Also trigger when the user mentions Xray issue keys
  (like OTR-1065, XSP-123) in the context of test management, or asks about test steps,
  test run statuses, or test execution data that can be fetched from Xray Cloud.
---

# xray-cli Skill

This skill teaches you to use the `xray` command-line tool for Xray Cloud test management.
The CLI is installed locally and communicates with Xray Cloud via GraphQL and REST APIs.

## Prerequisites

The `xray` CLI must be installed (`pip install .` from the project root). Authentication requires
either environment variables or a config file — check which is available before running commands.

### Quick auth check

```bash
# See if env vars are set
echo $XRAY_CLIENT_ID
# Or check for a config file
cat .xray-cli.ini 2>/dev/null || cat ~/.xray-cli.ini 2>/dev/null
```

If neither exists, tell the user they need to configure credentials before proceeding.

## Output Format

Always use `--json` when you need to process the output programmatically (parsing, filtering,
piping to other tools). Use plain text mode (the default) when the user just wants to read
the output.

Global flags like `--json`, `--verbose`, `--timeout` can be placed anywhere in the command.

## Command Reference

For full details on arguments and options, see `references/commands.md`.

### Fetching test details

```bash
# Get a single test with its steps
xray test get OTR-1065 --json

# List tests with JQL filter
xray test list --jql "project = OTR" --limit 10 --json
```

The `test get` output includes: issue key, summary, status, priority, labels, test type,
test kind (Steps or Gherkin), and the full step list (action, data, expected result).

### Listing test executions

```bash
# List executions (optionally filter with JQL)
xray execution list --jql "project = OTR" --limit 20 --json

# Create a new execution
xray execution create --project OTR --summary "Regression v2.1" --test OTR-100 --test OTR-101
```

### Working with test runs

A "test run" is the intersection of a test and an execution — it tracks the status of a
specific test within a specific execution.

```bash
# List all runs in an execution
xray run list --execution OTR-1168 --json

# List runs for a specific test across executions
xray run list --test OTR-1065 --json

# Show only failed runs
xray run list --execution OTR-1168 --failed-only --json

# Filter by status
xray run list --execution OTR-1168 --status PASS --json

# Update a run's status
xray run update-status <run_id> PASS

# Attach evidence (screenshot, log, etc.)
xray run add-evidence <run_id> path/to/screenshot.png
```

The `--test` and `--execution` flags are repeatable — pass multiple to filter by several
keys at once.

### Importing results

```bash
# Import Xray JSON format
xray results import xray-json results.json --project OTR --execution OTR-456

# Import JUnit XML format
xray results import junit results.xml --project OTR
```

### Other entities

```bash
# Preconditions
xray precondition list --jql "project = OTR" --json

# Test sets
xray test-set list --jql "project = OTR" --json

# Test plans
xray test-plan list --jql "project = OTR" --json

# Folders
xray folder list --project OTR --path /Regression --json
```

### Raw GraphQL queries

```bash
# Run an arbitrary GraphQL query
xray graphql '{ getTests(limit: 5) { total results { issueId } } }' --json

# With variables
xray graphql 'query($jql: String) { getTests(jql: $jql, limit: 10) { total } }' \
  --variables '{"jql": "project = OTR"}' --json

# From a file
xray graphql --file query.graphql --json

# From stdin
echo '{ getTests(limit: 5) { total } }' | xray graphql - --json
```

## Pagination

All `list` commands support `--limit N` (1-100, default 50) and `--start N` (offset, default 0).
To page through results, increment `--start` by the limit each time.

## Error Handling

The CLI uses specific exit codes — if a command fails, check the exit code:

| Code | Meaning | What to do |
|------|---------|------------|
| 0 | Success | All good |
| 2 | Bad arguments | Check command syntax |
| 3 | Config error | Check credentials/config file |
| 4 | Auth error | Verify client_id/client_secret |
| 5 | Network error | Check connectivity, try --timeout |
| 6 | API/resolution error | Verify issue key exists |
| 7 | Import error | Check file format |

If you get exit code 4 (auth error), the credentials are likely wrong — ask the user to
verify them. If you get exit code 6, the issue key might not exist or might be a different
issue type than expected.

## Common Workflows

### Get all test steps for a test case
```bash
xray test get OTR-1065 --json | jq '.steps[] | {action, result}'
```

### Find failing tests in an execution
```bash
xray run list --execution OTR-1168 --failed-only --json
```

### Create an execution and add tests to it
```bash
xray execution create --project OTR --summary "Sprint 42 regression" \
  --test OTR-100 --test OTR-101 --test OTR-102
```

### Check a test's status across multiple executions
```bash
xray run list --test OTR-1065 --json
```
