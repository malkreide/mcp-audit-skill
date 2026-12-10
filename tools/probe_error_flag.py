#!/usr/bin/env python3
"""Kommt ein Fehler am Flag an? Modus 3 von `OBS-001`, mit einem echten Client.

Startet einen MCP-Server ueber stdio, ruft **ein** Werkzeug mit **einer**
Argumentmenge auf und vergleicht `isError` im Ergebnis mit der Erwartung.

Warum ein echter Client und nicht der Quelltext: Ob ein Fehler am Flag
ankommt, entscheidet das SDK, nicht der Handler. Ein Handler, der
`{"isError": True, ...}` zurueckgibt, sieht im Code-Review wie ein
Ausfuehrungsfehler aus — `MCPServer` (SDK 2.x) serialisiert das Dict aber als
gewoehnliches Ergebnis, und das Flag steht auf `false`. Gemessen am
2026-12-10 an acht Servern des Portfolios: Jeder meldete den Fehler im Text,
keiner am Flag. Ein Client, der nur das Flag liest (`mcpfs` macht daraus den
Exit-Code eines Shell-Skripts), sah acht Erfolge.

Zwei Messungen gehoeren zusammen, eine allein beweist nichts:

    --expect error    provozierter Fehler (ungueltige ID, Pflichtfeld leer):
                      Flag muss `true` sein UND der Text muss den Fehler nennen
    --expect result   leere Suche (Begriff ohne Treffer): Flag muss `false`
                      sein — ein Server, der alles zum Fehler macht, besteht
                      die erste Messung und luegt in die andere Richtung

Exit-Codes (drei Ausgaenge, SKILL.md §2.6):

    0   gemessen, Flag wie erwartet                  -> pass
    1   gemessen, Flag oder Text wie nicht erwartet  -> fail
    3   nicht gemessen (Server startet nicht, Werkzeug fehlt, SDK fehlt,
        Zeitlimit)                                   -> todo, nie pass

Aufruf (alles nach `--` ist der Startbefehl des Servers):

    python tools/probe_error_flag.py --tool get_firm \\
        --args '{"uid": "CHE-000.000.000"}' --expect error \\
        -- uvx --from register-mcp register-mcp

Die Ausgabe ist eine JSON-Zeile auf stdout, als Evidenz fuer das Finding.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tools.path_utils import force_utf8_stdio, install_hint  # noqa: E402

PASS, FAIL, NOT_MEASURED = 0, 1, 3

# Praefix, den `MCPServer` (SDK 2.0.0) vor JEDE Ausnahme aus einem Handler
# setzt, `ToolError` wie ungefangene: "Error executing tool <name>: <str(e)>".
# Gemessen in tests/test_probe_error_flag.py. Kein Urteil, nur Evidenz: Die
# Meldung bleibt in beiden Faellen erhalten. Ob `str(e)` dabei Interna
# preisgibt, ist die Frage von `OBS-002`, nicht von dieser Probe.
SDK_PREFIX = "Error executing tool"

# Schluessel, an denen ein Fehler im Ergebnis zu erkennen ist, wenn er das
# Flag verfehlt hat. Nur fuer die Evidenz, nicht fuer das Urteil: Das Urteil
# faellt allein am Flag.
_ERROR_KEYS = ("error", "errors", "fehler", "is_error", "isError", "hint")


def _error_like_keys(structured: object, text: str = "") -> list[str]:
    """Fehlerartige Schluessel im Ergebnis, eine Ebene tief.

    `MCPServer` packt Rueckgaben mit Union-Typ als `{"result": {...}}` ein;
    diese Huelle wird geoeffnet, sonst saehe man den Fehler nicht. Ein
    untypisiertes `-> dict` liefert gar kein `structured_content`, nur das
    Dict als JSON-Text; dann wird der Text gelesen.
    """
    if structured is None and text:
        try:
            structured = json.loads(text)
        except ValueError:
            return []
    if isinstance(structured, dict) and set(structured) == {"result"}:
        structured = structured["result"]
    if not isinstance(structured, dict):
        return []
    return [k for k in _ERROR_KEYS if structured.get(k)]


def judge(expect: str, is_error: bool, text: str) -> tuple[int, str]:
    """Das Urteil, getrennt vom Transport, damit es ohne Server testbar ist."""
    if expect == "error":
        if not is_error:
            return FAIL, "Fehler kam als Ergebnis an (isError=false)"
        if not text.strip():
            return FAIL, "isError=true, aber ohne Meldung"
        return PASS, "Fehler am Flag, mit Meldung"
    if is_error:
        return FAIL, "leeres Ergebnis kam als Fehler an (isError=true)"
    return PASS, "Ergebnis ohne Flag"


async def _call(command: list[str], tool: str, args: dict, timeout: float):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(command=command[0], args=command[1:])
    async with (
        stdio_client(params) as (read, write),
        ClientSession(read, write) as session,
    ):
        await asyncio.wait_for(session.initialize(), timeout)
        names = [t.name for t in (await session.list_tools()).tools]
        if tool not in names:
            return None, names
        result = await asyncio.wait_for(session.call_tool(tool, args), timeout)
        return result, names


def main(argv: list[str] | None = None) -> int:
    force_utf8_stdio()
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--" not in argv:
        print("Startbefehl fehlt: Er steht nach `--`.", file=sys.stderr)
        return NOT_MEASURED
    split = argv.index("--")
    own, command = argv[:split], argv[split + 1 :]

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tool", required=True)
    parser.add_argument("--args", default="{}", help="Argumente als JSON-Objekt")
    parser.add_argument("--expect", required=True, choices=("error", "result"))
    parser.add_argument("--timeout", type=float, default=60.0)
    opts = parser.parse_args(own)

    out: dict = {"tool": opts.tool, "expect": opts.expect}

    def report(code: int, reason: str) -> int:
        out["exit"] = code
        out["reason"] = reason
        print(json.dumps(out, ensure_ascii=False))
        return code

    if not command:
        return report(NOT_MEASURED, "Startbefehl nach `--` ist leer")
    try:
        arguments = json.loads(opts.args)
    except json.JSONDecodeError as exc:
        return report(NOT_MEASURED, f"--args ist kein JSON: {exc}")
    if not isinstance(arguments, dict):
        return report(NOT_MEASURED, "--args muss ein JSON-Objekt sein")

    try:
        import mcp  # noqa: F401
    except ImportError:
        print(
            "Das MCP-SDK fehlt im Python dieses Werkzeugs:\n  " + install_hint("mcp"),
            file=sys.stderr,
        )
        return report(NOT_MEASURED, "MCP-SDK nicht installiert")

    try:
        result, names = asyncio.run(_call(command, opts.tool, arguments, opts.timeout))
    except TimeoutError:
        return report(NOT_MEASURED, f"Zeitlimit {opts.timeout:g} s erreicht")
    except Exception as exc:  # Server startet nicht, Protokollfehler, ...
        return report(NOT_MEASURED, f"Server nicht erreichbar: {exc!r}"[:400])

    if result is None:
        out["tools"] = names
        return report(NOT_MEASURED, f"Werkzeug {opts.tool!r} nicht gefunden")

    text = " ".join(
        getattr(c, "text", "")
        for c in result.content
        if getattr(c, "type", "") == "text"
    )
    out["is_error"] = bool(result.is_error)
    out["text_head"] = text[:300]
    out["error_like_keys"] = _error_like_keys(result.structured_content, text)
    out["sdk_prefix"] = text.startswith(SDK_PREFIX)
    code, reason = judge(opts.expect, bool(result.is_error), text)
    return report(code, reason)


if __name__ == "__main__":
    sys.exit(main())
