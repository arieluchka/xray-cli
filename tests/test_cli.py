"""Tests for the CLI entry point, parser, and bootstrap."""

import unittest

from xray_cli.cli import main
from xray_cli.errors import EXIT_USAGE_ERROR


class TestCliHelp(unittest.TestCase):
    """Verify the CLI boots and can display help."""

    def test_help_flag_exits_zero(self):
        with self.assertRaises(SystemExit) as ctx:
            main(["--help"])
        self.assertEqual(ctx.exception.code, 0)

    def test_version_flag(self):
        with self.assertRaises(SystemExit) as ctx:
            main(["--version"])
        self.assertEqual(ctx.exception.code, 0)

    def test_no_command_returns_usage_error(self):
        result = main([])
        self.assertEqual(result, EXIT_USAGE_ERROR)


class TestCliGlobalFlags(unittest.TestCase):
    """Verify global flags are parsed without crashing."""

    def test_verbose_flag_parses(self):
        # No command → usage error, but parsing should succeed
        result = main(["--verbose"])
        self.assertEqual(result, EXIT_USAGE_ERROR)

    def test_quiet_flag_parses(self):
        result = main(["--quiet"])
        self.assertEqual(result, EXIT_USAGE_ERROR)

    def test_json_flag_parses(self):
        result = main(["--json"])
        self.assertEqual(result, EXIT_USAGE_ERROR)

    def test_timeout_flag_parses(self):
        result = main(["--timeout", "60"])
        self.assertEqual(result, EXIT_USAGE_ERROR)

    def test_config_flag_parses(self):
        result = main(["--config", "/nonexistent"])
        self.assertEqual(result, EXIT_USAGE_ERROR)


if __name__ == "__main__":
    unittest.main()
