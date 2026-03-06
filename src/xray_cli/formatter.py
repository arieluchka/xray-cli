"""Output formatter for rendering domain results as text or JSON."""

import json
import sys


def render(data, mode="text", stream=None):
    """Render data in the specified output mode.

    Args:
        data: A dict, list, or domain object to render.
        mode: 'text' for human-readable output, 'json' for machine-readable.
        stream: Output stream (defaults to sys.stdout).
    """
    if stream is None:
        stream = sys.stdout

    if mode == "json":
        _render_json(data, stream)
    else:
        _render_text(data, stream)


def _render_json(data, stream):
    """Emit structured JSON output."""
    json.dump(data, stream, indent=2, default=str)
    stream.write("\n")


def _render_text(data, stream):
    """Emit human-readable text output."""
    if isinstance(data, dict):
        renderer = _TEXT_RENDERERS.get(data.get("_type"))
        if renderer:
            renderer(data, stream)
            return
    # Fallback: simple key-value dump
    _render_dict_flat(data, stream)


def _render_dict_flat(data, stream):
    """Generic flat rendering for dicts."""
    if isinstance(data, dict):
        for key, value in data.items():
            if key.startswith("_"):
                continue
            stream.write(f"{key}: {value}\n")
    elif isinstance(data, list):
        for item in data:
            _render_dict_flat(item, stream)
            stream.write("\n")
    else:
        stream.write(str(data) + "\n")


def render_execution_list(data, stream):
    """Render a paged list of executions."""
    total = data.get("total", 0)
    start = data.get("start", 0)
    limit = data.get("limit", 0)
    results = data.get("results", [])

    stream.write(f"Test Executions ({len(results)} of {total})\n")
    if total > 0:
        stream.write(f"Page: start={start}, limit={limit}\n")
    stream.write("-" * 60 + "\n")

    if not results:
        stream.write("No executions found.\n")
        return

    for ex in results:
        key = ex.get("issue_key", ex.get("issueId", "?"))
        summary = ex.get("summary", "")
        stream.write(f"  {key}")
        if summary:
            stream.write(f"  {summary}")
        stream.write("\n")


def render_message(message, stream=None):
    """Render a simple message."""
    if stream is None:
        stream = sys.stdout
    stream.write(message + "\n")


# Registry of type-specific text renderers
_TEXT_RENDERERS = {
    "execution_list": render_execution_list,
}
