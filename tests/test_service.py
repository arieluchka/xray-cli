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


class TestGetTest(unittest.TestCase):
    """Service layer must fetch and transform a single test."""

    def _make_service(self, responses):
        """Create a service where execute returns different values per call."""
        mock_gql = MagicMock()
        if isinstance(responses, list):
            mock_gql.execute.side_effect = responses
        else:
            mock_gql.execute.return_value = responses
        return XrayService(mock_gql), mock_gql

    def test_get_test_basic(self):
        # First call: resolve issue key; Second call: getTest
        responses = [
            {"getTests": {"results": [{"issueId": "111", "jira": {"key": "XSP-1"}}]}},
            {"getTest": {
                "issueId": "111",
                "testType": {"name": "Manual", "kind": "Steps"},
                "gherkin": None,
                "steps": [
                    {"id": "s1", "action": "Click button", "data": "", "result": "Dialog opens"},
                ],
                "jira": {
                    "key": "XSP-1",
                    "summary": "Login Test",
                    "status": {"name": "Open"},
                    "priority": "High",
                    "labels": ["smoke"],
                },
            }},
        ]
        service, _ = self._make_service(responses)
        result = service.get_test("XSP-1")

        self.assertEqual(result["_type"], "test_detail")
        self.assertEqual(result["issue_key"], "XSP-1")
        self.assertEqual(result["summary"], "Login Test")
        self.assertEqual(result["test_type"], "Manual")
        self.assertEqual(result["test_kind"], "Steps")
        self.assertEqual(len(result["steps"]), 1)
        self.assertEqual(result["steps"][0]["action"], "Click button")

    def test_get_test_with_gherkin(self):
        responses = [
            {"getTests": {"results": [{"issueId": "222", "jira": {"key": "XSP-2"}}]}},
            {"getTest": {
                "issueId": "222",
                "testType": {"name": "Cucumber", "kind": "Gherkin"},
                "gherkin": "Given I am logged in\nWhen I click logout\nThen I see the login page",
                "steps": [],
                "jira": {"key": "XSP-2", "summary": "Logout BDD"},
            }},
        ]
        service, _ = self._make_service(responses)
        result = service.get_test("XSP-2")
        self.assertIn("Given I am logged in", result["gherkin"])


class TestListTests(unittest.TestCase):
    """Service layer must list tests with proper transformation."""

    def _make_service(self, gql_response):
        mock_gql = MagicMock()
        mock_gql.execute.return_value = gql_response
        return XrayService(mock_gql), mock_gql

    def test_basic_test_listing(self):
        gql_data = {
            "getTests": {
                "total": 1,
                "start": 0,
                "limit": 50,
                "results": [
                    {
                        "issueId": "333",
                        "testType": {"name": "Manual", "kind": "Steps"},
                        "jira": {"key": "XSP-3", "summary": "Test A", "status": {"name": "Open"}},
                    },
                ],
            }
        }
        service, _ = self._make_service(gql_data)
        result = service.list_tests(jql="project = XSP")
        self.assertEqual(result["_type"], "test_list")
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["results"][0]["issue_key"], "XSP-3")
        self.assertEqual(result["results"][0]["test_type"], "Manual")

    def test_empty_test_listing(self):
        service, _ = self._make_service({"getTests": {"total": 0, "results": []}})
        result = service.list_tests()
        self.assertEqual(result["results"], [])


class TestListRuns(unittest.TestCase):
    """Service layer must list and filter runs."""

    def _make_service(self, gql_response):
        mock_gql = MagicMock()
        mock_gql.execute.return_value = gql_response
        return XrayService(mock_gql), mock_gql

    def _sample_runs(self):
        return {
            "getTestRuns": {
                "total": 3,
                "start": 0,
                "limit": 50,
                "results": [
                    {
                        "id": "run-1",
                        "status": {"name": "PASS", "color": "#00FF00", "description": "Passed"},
                        "test": {"issueId": "t1", "jira": {"key": "XSP-1", "summary": "Test A"}},
                        "testExecution": {"issueId": "e1", "jira": {"key": "XSP-100"}},
                    },
                    {
                        "id": "run-2",
                        "status": {"name": "FAIL", "color": "#FF0000", "description": "Failed"},
                        "test": {"issueId": "t2", "jira": {"key": "XSP-2", "summary": "Test B"}},
                        "testExecution": {"issueId": "e1", "jira": {"key": "XSP-100"}},
                    },
                    {
                        "id": "run-3",
                        "status": {"name": "TODO", "color": "#CCCCCC", "description": "Not run"},
                        "test": {"issueId": "t3", "jira": {"key": "XSP-3", "summary": "Test C"}},
                        "testExecution": {"issueId": "e1", "jira": {"key": "XSP-100"}},
                    },
                ],
            }
        }

    def test_basic_run_listing(self):
        service, _ = self._make_service(self._sample_runs())
        result = service.list_runs()
        self.assertEqual(result["_type"], "run_list")
        self.assertEqual(result["total"], 3)
        self.assertEqual(len(result["results"]), 3)
        self.assertEqual(result["results"][0]["run_id"], "run-1")
        self.assertEqual(result["results"][0]["status"], "PASS")
        self.assertEqual(result["results"][0]["test_key"], "XSP-1")

    def test_failed_only_filter(self):
        service, _ = self._make_service(self._sample_runs())
        result = service.list_runs(failed_only=True)
        statuses = [r["status"] for r in result["results"]]
        self.assertIn("FAIL", statuses)
        self.assertIn("TODO", statuses)
        self.assertNotIn("PASS", statuses)

    def test_status_filter(self):
        service, _ = self._make_service(self._sample_runs())
        result = service.list_runs(status="PASS")
        self.assertEqual(len(result["results"]), 1)
        self.assertEqual(result["results"][0]["status"], "PASS")

    def test_execution_keys_forwarded(self):
        service, mock_gql = self._make_service(
            {"getTestRuns": {"total": 0, "results": []}}
        )
        service.list_runs(execution_keys=["XSP-100"])
        variables = mock_gql.execute.call_args[0][1]
        self.assertEqual(variables["testExecIssueIds"], ["XSP-100"])

    def test_empty_runs(self):
        service, _ = self._make_service(
            {"getTestRuns": {"total": 0, "start": 0, "limit": 50, "results": []}}
        )
        result = service.list_runs()
        self.assertEqual(result["results"], [])


if __name__ == "__main__":
    unittest.main()
