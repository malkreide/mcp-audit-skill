"""`tools/probe_error_flag.py` gegen einen echten Server über stdio.

Der Server unten trägt jede Fehlerform, die am 2026-12-10 im Portfolio
gemessen wurde, als eigenes Werkzeug: das zurückgegebene Dict mit
`isError` (das Pass-Pattern, das `OBS-001` bis dahin lehrte), der
`str` mit Fehlertext, die ungefangene Ausnahme und der `ToolError`. Dazu die
leere Suche für die Gegenrichtung.

Gefahren wird über einen echten `ClientSession`, nicht über den Handler: Ob das
Flag ankommt, entscheidet das SDK, und genau das soll der Test sehen.
"""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
PROBE = REPO_ROOT / "tools" / "probe_error_flag.py"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.probe_error_flag import FAIL, NOT_MEASURED, PASS, judge  # noqa: E402

pytest.importorskip("mcp.server.mcpserver", reason="requirements-reference.txt")

SERVER = textwrap.dedent(
    """
    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError

    mcp = MCPServer("fixture")

    @mcp.tool()
    def raises_tool_error(uid: str) -> dict:
        raise ToolError(f"Unbekannte UID: {uid}. Format CHE-123.456.789.")

    @mcp.tool()
    def returns_is_error_dict(uid: str) -> dict:
        return {"isError": True, "content": [{"type": "text", "text": "not found"}]}

    @mcp.tool()
    def returns_error_field(uid: str) -> dict:
        return {"error": "upstream 503", "hint": "spaeter erneut"}

    @mcp.tool()
    def returns_error_string(uid: str) -> str:
        return f"Fehler: {uid} nicht gefunden"

    @mcp.tool()
    def raises_unhandled(uid: str) -> dict:
        raise ValueError("kaputt")

    @mcp.tool()
    def empty_search(query: str) -> dict:
        return {"results": [], "total": 0}

    @mcp.tool()
    def empty_search_as_error(query: str) -> dict:
        raise ToolError("Keine Treffer")

    mcp.run()
    """
)


@pytest.fixture(scope="module")
def server(tmp_path_factory) -> list[str]:
    path = tmp_path_factory.mktemp("srv") / "fixture_server.py"
    path.write_text(SERVER, encoding="utf-8")
    return [sys.executable, str(path)]


def probe(server: list[str], tool: str, expect: str, args: dict | None = None):
    arguments = args if args is not None else {"uid": "CHE-000.000.000"}
    proc = subprocess.run(
        [
            sys.executable,
            str(PROBE),
            "--tool",
            tool,
            "--args",
            json.dumps(arguments),
            "--expect",
            expect,
            "--timeout",
            "30",
            "--",
            *server,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    line = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "{}"
    return proc.returncode, json.loads(line)


@pytest.mark.parametrize(
    "tool",
    ["returns_is_error_dict", "returns_error_field", "returns_error_string"],
)
def test_error_returned_as_result_fails(server, tool):
    code, out = probe(server, tool, "error")
    assert code == FAIL, out
    assert out["is_error"] is False


def test_is_error_dict_keeps_the_key_visible_as_evidence(server):
    _, out = probe(server, "returns_is_error_dict", "error")
    assert "isError" in out["error_like_keys"]


def test_error_field_is_visible_as_evidence(server):
    _, out = probe(server, "returns_error_field", "error")
    assert out["error_like_keys"] == ["error", "hint"]


def test_tool_error_passes(server):
    code, out = probe(server, "raises_tool_error", "error")
    assert code == PASS, out
    assert out["is_error"] is True
    assert "Unbekannte UID" in out["text_head"]


def test_unhandled_exception_passes_like_tool_error(server):
    """SDK 2.0.0 behandelt beide gleich: Flag gesetzt, Meldung erhalten.

    Die erste Fassung dieser Probe nahm an, eine ungefangene Ausnahme verliere
    ihre Meldung, und urteilte am Präfix. Dieser Test hat das widerlegt.
    """
    code, out = probe(server, "raises_unhandled", "error")
    assert code == PASS, out
    assert out["is_error"] is True
    assert out["sdk_prefix"] is True
    assert "kaputt" in out["text_head"]


def test_empty_search_passes_as_result(server):
    code, out = probe(server, "empty_search", "result", {"query": "xqzvjkwq"})
    assert code == PASS, out


def test_empty_search_as_error_fails(server):
    code, out = probe(server, "empty_search_as_error", "result", {"query": "xq"})
    assert code == FAIL, out
    assert out["is_error"] is True


def test_missing_tool_is_not_measured(server):
    code, out = probe(server, "gibt_es_nicht", "error")
    assert code == NOT_MEASURED, out
    assert "raises_tool_error" in out["tools"]


def test_dead_server_is_not_measured():
    code, out = probe([sys.executable, "-c", "import sys; sys.exit(1)"], "x", "error")
    assert code == NOT_MEASURED, out


def test_missing_command_is_not_measured():
    proc = subprocess.run(
        [sys.executable, str(PROBE), "--tool", "x", "--expect", "error"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    assert proc.returncode == NOT_MEASURED


@pytest.mark.parametrize(
    ("expect", "is_error", "text", "code"),
    [
        ("error", True, "Unbekannte UID", PASS),
        ("error", False, "Fehler: nicht gefunden", FAIL),
        ("error", True, "", FAIL),
        ("error", True, "Error executing tool get_firm: Unbekannte UID", PASS),
        ("result", False, "[]", PASS),
        ("result", True, "Keine Treffer", FAIL),
    ],
)
def test_judge(expect, is_error, text, code):
    assert judge(expect, is_error, text)[0] == code
