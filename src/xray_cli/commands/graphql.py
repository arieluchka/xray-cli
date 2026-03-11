"""Command handler for raw GraphQL queries."""

import json
import sys

from xray_cli import formatter
from xray_cli.errors import ValidationError


def register(subparsers):
    """Register the graphql subcommand."""
    gql_parser = subparsers.add_parser(
        "graphql", help="Execute a raw GraphQL query against the Xray API"
    )
    gql_parser.add_argument(
        "query", nargs="?", default=None,
        help='GraphQL query string, or "-" to read from stdin',
    )
    gql_parser.add_argument(
        "--file", "-f", dest="query_file", default=None, metavar="PATH",
        help="Read the GraphQL query from a file",
    )
    gql_parser.add_argument(
        "--variables", default=None, metavar="JSON",
        help='JSON string of query variables (e.g. \'{"limit": 10}\')',
    )
    gql_parser.set_defaults(handler=handle_graphql)


def _build_service(config):
    from xray_cli.auth import TokenService
    from xray_cli.graphql_client import GraphQLClient

    token_service = TokenService(
        config.auth_url, config.client_id, config.client_secret,
        timeout=config.timeout_seconds,
    )
    return GraphQLClient(
        config.graphql_url, token_service,
        timeout=config.timeout_seconds,
    )


def handle_graphql(args, config):
    """Handle 'graphql' command -- execute a raw GraphQL query."""
    query = _resolve_query(args)
    variables = _parse_variables(args.variables)

    gql_client = _build_service(config)
    result = gql_client.execute(query, variables)

    output_mode = "json" if args.json_output else config.output
    formatter.render(result, mode=output_mode)
    return 0


def _resolve_query(args):
    """Determine the GraphQL query from args, file, or stdin."""
    if args.query_file:
        try:
            with open(args.query_file, "r") as f:
                query = f.read()
        except (IOError, OSError) as exc:
            raise ValidationError(f"Cannot read query file: {exc}")
        if not query.strip():
            raise ValidationError("Query file is empty")
        return query

    if args.query == "-":
        query = sys.stdin.read()
        if not query.strip():
            raise ValidationError("No query provided on stdin")
        return query

    if args.query:
        return args.query

    raise ValidationError(
        "No query provided. Pass a query string, use --file, or pipe to stdin with '-'"
    )


def _parse_variables(variables_str):
    """Parse the --variables JSON string into a dict."""
    if not variables_str:
        return None
    try:
        parsed = json.loads(variables_str)
    except json.JSONDecodeError as exc:
        raise ValidationError(f"Invalid JSON in --variables: {exc}")
    if not isinstance(parsed, dict):
        raise ValidationError("--variables must be a JSON object")
    return parsed
