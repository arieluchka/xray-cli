"""Tests for the Xray service layer."""

import unittest
from unittest.mock import MagicMock

from xray_cli.service import XrayService


class TestListExecutions(unittest.TestCase):
    """Service layer must transform GraphQL responses into stable shapes."""

    def _make_service(self, gql_response):
        mock_gql = MagicMock()
        mock_gql.execute.return_value = gql_response
        return XrayService(mock_gql), mock_gql

    def test_basic_listing(self):
        gql_data = {
            "getTestExecutions": {
                "total": 2,
                "start": 0,
                "limit": 50,
                "results": [
                    {
                        "issueId": "12345",
                        "jira": {
                            "key": "XSP-10",
                            "summary": "Sprint Execution",
                            "status": {"name": "In Progress"},
                        },
                    },
                    {
                        "issueId": "12346",
                        "jira": {
                            "key": "XSP-11",
                            "summary": "Release Execution",
                            "status": {"name": "Done"},
                        },
                    },
                ],
            }
        }
        service, mock_gql = self._make_service(gql_data)
        result = service.list_executions(jql="project = XSP", limit=50)

        self.assertEqual(result["total"], 2)
        self.assertEqual(len(result["results"]), 2)
        self.assertEqual(result["results"][0]["issue_key"], "XSP-10")
        self.assertEqual(result["results"][0]["summary"], "Sprint Execution")
        self.assertEqual(result["results"][0]["status"], "In Progress")
        self.assertEqual(result["_type"], "execution_list")

    def test_jql_forwarded(self):
        service, mock_gql = self._make_service({"getTestExecutions": {"total": 0, "results": []}})
        service.list_executions(jql="project = XSP AND status = Done")
        call_args = mock_gql.execute.call_args
        variables = call_args[0][1] if len(call_args[0]) > 1 else call_args[1].get("variables", {})
        self.assertEqual(variables["jql"], "project = XSP AND status = Done")

    def test_limit_capped_at_100(self):
        service, mock_gql = self._make_service({"getTestExecutions": {"total": 0, "results": []}})
        service.list_executions(limit=200)
        call_args = mock_gql.execute.call_args
        variables = call_args[0][1]
        self.assertEqual(variables["limit"], 100)

    def test_empty_results(self):
        service, _ = self._make_service({"getTestExecutions": {"total": 0, "start": 0, "limit": 50, "results": []}})
        result = service.list_executions()
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["results"], [])

    def test_missing_jira_fields(self):
        """Handle results where jira fields are missing or null."""
        gql_data = {
            "getTestExecutions": {
                "total": 1,
                "start": 0,
                "limit": 50,
                "results": [
                    {"issueId": "99999", "jira": None},
                ],
            }
        }
        service, _ = self._make_service(gql_data)
        result = service.list_executions()
        self.assertEqual(result["results"][0]["issueId"], "99999")


if __name__ == "__main__":
    unittest.main()
