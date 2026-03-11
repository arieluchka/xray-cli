"""Tests for the graphql command handler."""

import io
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from xray_cli.commands.graphql import handle_graphql, _resolve_query, _parse_variables
from xray_cli.errors import ValidationError


class TestResolveQuery(unittest.TestCase):
    """Test query resolution from various sources."""

    def test_query_from_argument(self):
        args = MagicMock()
        args.query = "{ getTests { total } }"
        args.query_file = None
        result = _resolve_query(args)
        self.assertEqual(result, "{ getTests { total } }")

    def test_query_from_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".graphql", delete=False) as f:
            f.write("query { getTests { total } }")
            f.flush()
            args = MagicMock()
            args.query = None
            args.query_file = f.name
        try:
            result = _resolve_query(args)
            self.assertEqual(result, "query { getTests { total } }")
        finally:
            os.unlink(f.name)

    def test_query_from_stdin(self):
        args = MagicMock()
        args.query = "-"
        args.query_file = None
        original_stdin = sys.stdin
        sys.stdin = io.StringIO("{ getTests { total } }")
        try:
            result = _resolve_query(args)
            self.assertEqual(result, "{ getTests { total } }")
        finally:
            sys.stdin = original_stdin

    def test_no_query_raises(self):
        args = MagicMock()
        args.query = None
        args.query_file = None
        with self.assertRaises(ValidationError):
            _resolve_query(args)

    def test_empty_file_raises(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".graphql", delete=False) as f:
            f.write("")
            f.flush()
            args = MagicMock()
            args.query = None
            args.query_file = f.name
        try:
            with self.assertRaises(ValidationError):
                _resolve_query(args)
        finally:
            os.unlink(f.name)

    def test_nonexistent_file_raises(self):
        args = MagicMock()
        args.query = None
        args.query_file = "/nonexistent/query.graphql"
        with self.assertRaises(ValidationError):
            _resolve_query(args)


class TestParseVariables(unittest.TestCase):
    """Test variable parsing."""

    def test_valid_json(self):
        result = _parse_variables('{"limit": 10, "jql": "project = OTR"}')
        self.assertEqual(result, {"limit": 10, "jql": "project = OTR"})

    def test_none_returns_none(self):
        self.assertIsNone(_parse_variables(None))

    def test_empty_string_returns_none(self):
        self.assertIsNone(_parse_variables(""))

    def test_invalid_json_raises(self):
        with self.assertRaises(ValidationError):
            _parse_variables("not json")

    def test_non_object_raises(self):
        with self.assertRaises(ValidationError):
            _parse_variables("[1, 2, 3]")


class TestHandleGraphql(unittest.TestCase):
    """Test the full handle_graphql command handler."""

    def test_basic_query(self):
        mock_gql = MagicMock()
        mock_gql.execute.return_value = {"getTests": {"total": 5}}

        args = MagicMock()
        args.query = "{ getTests { total } }"
        args.query_file = None
        args.variables = None
        args.json_output = True

        config = MagicMock()
        config.output = "json"

        with patch("xray_cli.commands.graphql._build_service", return_value=mock_gql):
            with patch("xray_cli.commands.graphql.formatter") as mock_fmt:
                result = handle_graphql(args, config)

        self.assertEqual(result, 0)
        mock_gql.execute.assert_called_once_with("{ getTests { total } }", None)
        mock_fmt.render.assert_called_once()

    def test_query_with_variables(self):
        mock_gql = MagicMock()
        mock_gql.execute.return_value = {"getTests": {"total": 1}}

        args = MagicMock()
        args.query = "query($jql: String) { getTests(jql: $jql) { total } }"
        args.query_file = None
        args.variables = '{"jql": "project = OTR"}'
        args.json_output = False

        config = MagicMock()
        config.output = "text"

        with patch("xray_cli.commands.graphql._build_service", return_value=mock_gql):
            with patch("xray_cli.commands.graphql.formatter"):
                result = handle_graphql(args, config)

        self.assertEqual(result, 0)
        mock_gql.execute.assert_called_once_with(
            "query($jql: String) { getTests(jql: $jql) { total } }",
            {"jql": "project = OTR"},
        )


if __name__ == "__main__":
    unittest.main()
