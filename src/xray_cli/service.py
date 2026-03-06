"""Xray service layer — stable internal API for CLI command handlers."""

from xray_cli import log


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


class XrayService:
    """Encapsulates Xray API operations for the CLI."""

    def __init__(self, graphql_client, rest_client=None):
        self._gql = graphql_client
        self._rest = rest_client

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
