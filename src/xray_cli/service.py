"""Xray service layer — stable internal API for CLI command handlers."""

from xray_cli import log
from xray_cli.resolver import IssueResolver


# GraphQL document for listing test executions
_GET_TEST_EXECUTIONS = """\
query GetTestExecutions($jql: String, $issueIds: [String], $limit: Int!, $start: Int) {
    getTestExecutions(jql: $jql, issueIds: $issueIds, limit: $limit, start: $start) {
        total
        start
        limit
        results {
            issueId
            jira(fields: ["summary", "key", "status"])
        }
    }
}
"""

# GraphQL document for getting a single test
_GET_TEST = """\
query GetTest($issueId: String!) {
    getTest(issueId: $issueId) {
        issueId
        testType {
            name
            kind
        }
        gherkin
        steps {
            id
            action
            data
            result
        }
        jira(fields: ["summary", "key", "status", "priority", "labels"])
    }
}
"""

# GraphQL document for listing tests
_GET_TESTS = """\
query GetTests($jql: String, $limit: Int!, $start: Int) {
    getTests(jql: $jql, limit: $limit, start: $start) {
        total
        start
        limit
        results {
            issueId
            testType {
                name
                kind
            }
            jira(fields: ["summary", "key", "status"])
        }
    }
}
"""


class XrayService:
    """Encapsulates Xray API operations for the CLI."""

    def __init__(self, graphql_client, rest_client=None):
        self._gql = graphql_client
        self._rest = rest_client
        self._resolver = IssueResolver(graphql_client)

    def list_executions(self, jql=None, issue_keys=None, limit=50, start=0):
        """List test executions, optionally filtered by JQL or issue keys.

        Returns a dict with total, start, limit, and results.
        """
        variables = {"limit": min(limit, 100), "start": start}
        if jql:
            variables["jql"] = jql
        if issue_keys:
            variables["issueIds"] = issue_keys

        log.debug("Listing executions: %s", variables)
        data = self._gql.execute(_GET_TEST_EXECUTIONS, variables)

        raw = data.get("getTestExecutions", {})
        results = []
        for item in raw.get("results", []):
            record = {
                "issueId": item.get("issueId", ""),
            }
            jira = item.get("jira") or {}
            if isinstance(jira, dict):
                record["issue_key"] = jira.get("key", "")
                record["summary"] = jira.get("summary", "")
                status = jira.get("status")
                if isinstance(status, dict):
                    record["status"] = status.get("name", "")
                elif isinstance(status, str):
                    record["status"] = status
            results.append(record)

        return {
            "_type": "execution_list",
            "total": raw.get("total", 0),
            "start": raw.get("start", 0),
            "limit": raw.get("limit", limit),
            "results": results,
        }

    def get_test(self, issue_key):
        """Fetch a single test by issue key.

        Returns a dict with the test details.
        """
        issue_id = self._resolver.resolve(issue_key)
        log.debug("Getting test: %s (id=%s)", issue_key, issue_id)

        data = self._gql.execute(_GET_TEST, {"issueId": issue_id})
        raw = data.get("getTest", {})

        record = {
            "_type": "test_detail",
            "issueId": raw.get("issueId", issue_id),
        }

        # Jira fields
        jira = raw.get("jira") or {}
        if isinstance(jira, dict):
            record["issue_key"] = jira.get("key", issue_key)
            record["summary"] = jira.get("summary", "")
            status = jira.get("status")
            if isinstance(status, dict):
                record["status"] = status.get("name", "")
            elif isinstance(status, str):
                record["status"] = status
            record["priority"] = jira.get("priority", "")
            record["labels"] = jira.get("labels", [])

        # Test type
        test_type = raw.get("testType") or {}
        record["test_type"] = test_type.get("name", "")
        record["test_kind"] = test_type.get("kind", "")

        # Gherkin
        record["gherkin"] = raw.get("gherkin")

        # Steps
        steps = raw.get("steps") or []
        record["steps"] = [
            {
                "id": s.get("id", ""),
                "action": s.get("action", ""),
                "data": s.get("data", ""),
                "result": s.get("result", ""),
            }
            for s in steps
        ]

        return record

    def list_tests(self, jql=None, limit=50, start=0):
        """List tests, optionally filtered by JQL.

        Returns a dict with total, start, limit, and results.
        """
        variables = {"limit": min(limit, 100), "start": start}
        if jql:
            variables["jql"] = jql

        log.debug("Listing tests: %s", variables)
        data = self._gql.execute(_GET_TESTS, variables)

        raw = data.get("getTests", {})
        results = []
        for item in raw.get("results", []):
            record = {"issueId": item.get("issueId", "")}
            jira = item.get("jira") or {}
            if isinstance(jira, dict):
                record["issue_key"] = jira.get("key", "")
                record["summary"] = jira.get("summary", "")
                status = jira.get("status")
                if isinstance(status, dict):
                    record["status"] = status.get("name", "")
                elif isinstance(status, str):
                    record["status"] = status
            test_type = item.get("testType") or {}
            record["test_type"] = test_type.get("name", "")
            record["test_kind"] = test_type.get("kind", "")
            results.append(record)

        return {
            "_type": "test_list",
            "total": raw.get("total", 0),
            "start": raw.get("start", 0),
            "limit": raw.get("limit", limit),
            "results": results,
        }
