#!/usr/bin/env python3
"""Welche Server müssen in diesem Lauf auditiert werden — und warum?

Ein Portfolio-Lauf über alle Server kostet bei jedem Durchgang dasselbe, auch
wenn sich an 40 von 44 Servern seit dem letzten Audit nichts bewegt hat. Und er
erzeugt bei jedem Durchgang ein neues LLM-Urteil über unveränderten Code, das
vom letzten abweichen kann, ohne dass sich etwas geändert hat. Dieses Werkzeug
beantwortet vor dem Lauf die Frage, *welche* Server ein neues Audit brauchen,
und nach dem Lauf, *welche* es tatsächlich bekommen haben.

Ein Server ist fällig, wenn mindestens ein Auslöser greift:

  new      — Er hat noch nie ein Audit bekommen, das hier verzeichnet ist.
  head     — Der HEAD seines Default-Branches ist ein anderer als der
             auditierte.
  catalog  — Der Katalog (`checks/`) ist ein anderer als der, gegen den
             auditiert wurde. Das ist SKILL.md §5: ein Katalogwechsel ist ein
             Re-Audit-Auslöser.
  spec     — `mcp_spec_version` im Profil hat gewechselt. §5e: Die geprüfte
             Katalogmenge tauscht sich in beide Richtungen aus, ohne dass sich
             ein Check ändert.
  profile  — Ein anderes Profilfeld hat gewechselt; damit ändert sich, welche
             Checks anwendbar sind.
  age      — Das letzte Audit ist älter als `--max-age-days`. Der Grund ist
             der Upstream-Drift-Layer: `DRIFT-*` und `FID-*` messen die
             Quelle, und die Quelle bewegt sich ohne Commit im Server-Repo.
             Ein unveränderter HEAD heisst nicht, dass das Verdikt noch trägt.

DREI ZUSTÄNDE, DIE NICHT «AKTUELL» SIND. Wer nur «fällig» und «aktuell» kennt,
meldet jeden Server, den er nicht prüfen konnte, als aktuell — und das ist die
eine Auskunft, die schlimmer ist als keine (`OPS-005`):

  unreachable — `git ls-remote` hat keinen HEAD geliefert. Nicht auditiert,
                nicht aktuell, und der Exit-Code sagt es.
  deferred    — Fällig, aber über `--max-audits` hinaus. Namentlich gelistet,
                damit ein Budget-Deckel nicht still Server verschluckt.
  current     — Kein Auslöser greift. Nur dieser Zustand ist «aktuell».

NACH DEM LAUF ZÄHLT DER BEWEIS, NICHT DIE ABSICHT. `record` übernimmt einen
Server erst in den Zustand, wenn im Arbeitsverzeichnis ein Report aus *diesem*
Lauf liegt (nicht leer, `audit-meta.json` daneben, gestartet nach `--since`).
Der auditierte SHA und der Katalog-Hash kommen aus `audit-meta.json`, also aus
dem, wogegen tatsächlich gemessen wurde — nicht aus dem Plan. Zwischen Plan und
Audit kann ein Commit landen; der Zustand beschreibt dann den auditierten Baum,
und der nächste Plan sieht den neuen HEAD als fällig.

Usage:
    python tools/portfolio_changes.py plan --portfolio portfolio.yaml \
        --state audit-state.json [--catalog-dir checks/] \
        [--max-age-days 90] [--max-audits 8] [--format text|json|names]
    python tools/portfolio_changes.py record --portfolio portfolio.yaml \
        --state audit-state.json --work-dir ~/mcp-audit-runs \
        --since 2026-12-26T02:17:00+00:00 [--catalog-dir checks/] \
        [--format text|json] NAME [NAME ...]

Exit-Codes:
  0 — Plan vollständig bzw. jeder genannte Server hat einen Report
  1 — mindestens ein Server unerreichbar bzw. ohne Report aus diesem Lauf
  2 — Bedienfehler (Datei fehlt, YAML kaputt, Zustand unlesbar)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections.abc import Callable, Iterable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

# Bootstrap so tools.* imports work when invoked as a script.
_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from tools.audit_init import hash_catalog  # noqa: E402
from tools.path_utils import force_utf8_stdio  # noqa: E402

STATE_SCHEMA = 1
DEFAULT_MAX_AGE_DAYS = 90

#: Reihenfolge, in der Auslöser gemeldet werden. Fest statt nach Fundort,
#: damit zwei Läufe über denselben Zustand denselben Text erzeugen.
REASONS = ("new", "head", "catalog", "spec", "profile", "age")

#: `(repo-url) -> SHA oder None`. Als Parameter, damit Tests ohne Netz laufen;
#: die echte Fassung ist `remote_head`.
HeadResolver = Callable[[str], "str | None"]


class UsageError(Exception):
    """Bedienfehler: Exit 2, mit Meldung."""


# ---------------------------------------------------------------------------
# Eingaben
# ---------------------------------------------------------------------------


def load_portfolio(path: Path) -> list[dict[str, Any]]:
    """Liest `servers:` aus portfolio.yaml. Ein Eintrag ohne `name`/`repo` ist
    ein Bedienfehler und kein Server, den man überspringt."""
    if not path.is_file():
        raise UsageError(f"{path} nicht gefunden.")
    try:
        import yaml  # type: ignore[import-not-found]
    except ImportError:  # pragma: no cover
        from tools.path_utils import install_hint

        raise UsageError(
            "PyYAML wird zum Lesen von portfolio.yaml gebraucht. Installation "
            f"in das Python, das dieses Werkzeug ausfuehrt:\n  {install_hint('pyyaml')}"
        ) from None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise UsageError(f"{path}: YAML nicht lesbar: {exc}") from None
    servers = (data or {}).get("servers") if isinstance(data, dict) else None
    if not isinstance(servers, list) or not servers:
        raise UsageError(f"{path}: `servers:` fehlt oder ist leer.")
    seen: set[str] = set()
    for i, s in enumerate(servers):
        if not isinstance(s, dict) or not s.get("name") or not s.get("repo"):
            raise UsageError(f"{path}: servers[{i}] braucht `name` und `repo`.")
        if s["name"] in seen:
            raise UsageError(f"{path}: Server `{s['name']}` steht doppelt drin.")
        seen.add(s["name"])
    return servers


def load_state(path: Path) -> dict[str, Any]:
    """Ein fehlender Zustand ist ein leerer — der erste Lauf. Ein *unlesbarer*
    ist ein Fehler: Ihn als leer zu behandeln hiesse, jedes Audit der
    Vergangenheit zu vergessen und das ganze Portfolio neu zu fahren."""
    if not path.exists():
        return {"schema": STATE_SCHEMA, "servers": {}}
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise UsageError(f"{path}: Zustand nicht lesbar: {exc}") from None
    if not isinstance(state, dict) or state.get("schema") != STATE_SCHEMA:
        raise UsageError(
            f"{path}: unbekanntes Zustandsschema (erwartet schema={STATE_SCHEMA})."
        )
    state.setdefault("servers", {})
    return state


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def profile_hash(profile: Any) -> str:
    """Hash über das kanonisch serialisierte Profil — Schlüsselreihenfolge und
    YAML-Formatierung ändern ihn nicht, ein geänderter Wert schon."""
    blob = json.dumps(profile or {}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def spec_version(profile: Any) -> str:
    if isinstance(profile, dict):
        return str(profile.get("mcp_spec_version", "") or "")
    return ""


def remote_head(repo: str) -> str | None:
    """SHA des Default-Branches über `git ls-remote --symref <repo> HEAD`.

    `HEAD` des Remotes statt eines angenommenen `main`: Im Portfolio laufen
    Repos auf `master`, und eine Annahme liest dort einen Branch, den es nicht
    gibt — oder einen veralteten, den es noch gibt.
    """
    try:
        proc = subprocess.run(
            ["git", "ls-remote", "--symref", repo, "HEAD"],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) == 2 and parts[1] == "HEAD" and not parts[0].startswith("ref:"):
            return parts[0].strip() or None
    return None


def _parse_time(value: str) -> datetime:
    dt = datetime.fromisoformat(value)
    return dt if dt.tzinfo else dt.replace(tzinfo=UTC)


# ---------------------------------------------------------------------------
# plan
# ---------------------------------------------------------------------------


def reasons_for(
    server: dict[str, Any],
    entry: dict[str, Any] | None,
    *,
    head: str,
    catalog: str,
    now: datetime,
    max_age_days: int,
) -> list[str]:
    if not entry:
        return ["new"]
    found: set[str] = set()
    if entry.get("target_sha") != head:
        found.add("head")
    if entry.get("catalog_hash") != catalog:
        found.add("catalog")
    profile = server.get("profile")
    if entry.get("mcp_spec_version", "") != spec_version(profile):
        found.add("spec")
    elif entry.get("profile_hash") != profile_hash(profile):
        # `spec` ist ein Profilwechsel mit eigenem Namen; beide zu melden
        # hiesse, denselben Auslöser zweimal zu zählen.
        found.add("profile")
    if max_age_days > 0:
        audited_at = entry.get("audited_at")
        if not audited_at or now - _parse_time(audited_at) > timedelta(
            days=max_age_days
        ):
            found.add("age")
    return [r for r in REASONS if r in found]


def plan(
    servers: list[dict[str, Any]],
    state: dict[str, Any],
    *,
    catalog: str,
    now: datetime,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    max_audits: int = 0,
    resolve: HeadResolver = remote_head,
) -> dict[str, Any]:
    """Ordnet jedem Server genau einen Zustand zu. Die Fälligen werden nach
    Alter des letzten Audits sortiert (nie auditiert = am ältesten), damit ein
    Budget-Deckel zuerst die Server bedient, deren Verdikt am wenigsten trägt.
    """
    known = state.get("servers", {})
    heads: dict[str, str | None] = {}
    rows: list[dict[str, Any]] = []
    for s in servers:
        repo = s["repo"]
        if repo not in heads:
            # Verschachtelte Server teilen sich ein Repo: ein Remote-Aufruf.
            heads[repo] = resolve(repo)
        head = heads[repo]
        entry = known.get(s["name"])
        row: dict[str, Any] = {
            "name": s["name"],
            "repo": repo,
            "remote_sha": head or "",
            "last_audited_at": (entry or {}).get("audited_at", ""),
            "last_sha": (entry or {}).get("target_sha", ""),
            "reasons": [],
        }
        if head is None:
            row["status"] = "unreachable"
        else:
            row["reasons"] = reasons_for(
                s, entry, head=head, catalog=catalog, now=now, max_age_days=max_age_days
            )
            row["status"] = "due" if row["reasons"] else "current"
        rows.append(row)

    def age_key(r: dict[str, Any]) -> tuple[datetime, str]:
        # Als Zeitpunkt, nicht als Text: audit_init schreibt die lokale Zone,
        # und `…T09:00+02:00` ist früher als `…T08:00+00:00`.
        at = r["last_audited_at"]
        return (_parse_time(at) if at else datetime.min.replace(tzinfo=UTC), r["name"])

    due = sorted((r for r in rows if r["status"] == "due"), key=age_key)
    if max_audits > 0:
        for r in due[max_audits:]:
            r["status"] = "deferred"

    order = {r["name"]: i for i, r in enumerate(due)}
    rows.sort(key=lambda r: (order.get(r["name"], len(order)), r["name"]))
    counts = {
        k: sum(1 for r in rows if r["status"] == k)
        for k in ("due", "deferred", "current", "unreachable")
    }
    return {
        "generated_at": now.isoformat(),
        "catalog_hash": catalog,
        "max_age_days": max_age_days,
        "max_audits": max_audits,
        "total": len(rows),
        "counts": counts,
        "servers": rows,
    }


def render_plan_text(result: dict[str, Any]) -> str:
    c = result["counts"]
    lines = [
        f"Plan {result['generated_at']} — {result['total']} Server: "
        f"{c['due']} fällig, {c['deferred']} zurückgestellt, "
        f"{c['current']} aktuell, {c['unreachable']} unerreichbar",
        "",
    ]
    marks = {"due": "→", "deferred": "…", "current": "✓", "unreachable": "?"}
    for r in result["servers"]:
        why = f"  [{', '.join(r['reasons'])}]" if r["reasons"] else ""
        lines.append(f"  {marks[r['status']]} {r['status']:<11} {r['name']}{why}")
    if c["deferred"]:
        lines += [
            "",
            f"  {c['deferred']} fällige Server über --max-audits hinaus; "
            "sie stehen im nächsten Lauf vorn.",
        ]
    if c["unreachable"]:
        lines += [
            "",
            "  Unerreichbar heisst NICHT aktuell: kein HEAD, also kein "
            "Vergleich. Repo-URL und Zugriff prüfen.",
        ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# record
# ---------------------------------------------------------------------------


def find_report(
    audits_dir: Path, since: datetime
) -> tuple[Path, dict[str, Any]] | None:
    """Jüngster Lauf unter `audits/`, der als Beweis taugt: `audit-meta.json`
    lesbar, `started_at` nicht vor `since`, `audit-report.md` nicht leer.

    Ein leerer Report ist kein Report — dieselbe Lehre wie bei
    `carry_forward.py`: Eine Prüfung, die nach Existenz statt Inhalt fragt,
    hat sechzehn Null-Byte-Findings durchgelassen.
    """
    if not audits_dir.is_dir():
        return None
    best: tuple[datetime, Path, dict[str, Any]] | None = None
    for meta_path in audits_dir.glob("*/audit-meta.json"):
        run = meta_path.parent
        report = run / "audit-report.md"
        if not report.is_file() or not report.read_text(encoding="utf-8").strip():
            continue
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            started = _parse_time(meta["audit_meta"]["started_at"])
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
            continue
        if started < since:
            continue
        if best is None or started > best[0]:
            best = (started, run, meta)
    return (best[1], best[2]) if best else None


def _checkout_head(checkout: Path) -> str:
    proc = subprocess.run(
        ["git", "-C", str(checkout), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.stdout.strip() if proc.returncode == 0 else ""


def record(
    names: Iterable[str],
    servers: list[dict[str, Any]],
    state: dict[str, Any],
    *,
    work_dir: Path,
    since: datetime,
    catalog: str,
    now: datetime,
) -> dict[str, Any]:
    by_name = {s["name"]: s for s in servers}
    recorded: list[dict[str, Any]] = []
    missing: list[dict[str, str]] = []
    for name in names:
        server = by_name.get(name)
        if server is None:
            missing.append({"name": name, "why": "nicht in portfolio.yaml"})
            continue
        checkout = work_dir / name
        found = find_report(checkout / "audits", since)
        if found is None:
            missing.append(
                {"name": name, "why": "kein nicht-leerer Report aus diesem Lauf"}
            )
            continue
        run, meta = found
        am = meta.get("audit_meta", {})
        sha, sha_source = am.get("target_sha", ""), "audit-meta"
        if not sha:
            # audit_init schreibt target_sha nur mit --target-repo. Der Checkout
            # ist genau der Baum, den audit-portfolio.sh direkt davor geholt
            # hat — die Herkunft steht trotzdem dabei, damit niemand sie für
            # eine Messung von audit_init hält.
            sha, sha_source = _checkout_head(checkout), "checkout"
        if not sha:
            missing.append({"name": name, "why": "auditierter SHA nicht bestimmbar"})
            continue
        findings_dir = run / "findings"
        findings = (
            sum(1 for p in findings_dir.glob("*.md") if p.stat().st_size > 0)
            if findings_dir.is_dir()
            else 0
        )
        profile = server.get("profile")
        entry = {
            "repo": server["repo"],
            "target_sha": sha,
            "sha_source": sha_source,
            "catalog_hash": am.get("catalog_hash") or catalog,
            "profile_hash": profile_hash(profile),
            "mcp_spec_version": spec_version(profile),
            "audited_at": am.get("started_at") or now.isoformat(),
            "run_id": am.get("run_id", run.name),
            "findings": findings,
        }
        state.setdefault("servers", {})[name] = entry
        recorded.append({"name": name, "report": str(run / "audit-report.md"), **entry})
    return {"recorded": recorded, "missing": missing}


def render_record_text(result: dict[str, Any]) -> str:
    lines = [
        f"Verzeichnet: {len(result['recorded'])}, ohne Report: {len(result['missing'])}"
    ]
    for r in result["recorded"]:
        lines.append(
            f"  ✓ {r['name']}  {r['target_sha'][:12]} ({r['sha_source']}), "
            f"{r['findings']} Findings"
        )
    for m in result["missing"]:
        lines.append(f"  ✗ {m['name']}  — {m['why']}; bleibt im nächsten Plan fällig")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="portfolio_changes", description=__doc__.split("\n")[0]
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--portfolio", type=Path, default=Path("portfolio.yaml"))
        sp.add_argument("--state", type=Path, default=Path("audit-state.json"))
        sp.add_argument("--catalog-dir", type=Path, default=_REPO_ROOT / "checks")
        sp.add_argument("--now", help="ISO-Zeitpunkt statt der Uhr (Tests).")

    sp = sub.add_parser("plan", help="fällige Server bestimmen")
    common(sp)
    sp.add_argument(
        "--max-age-days",
        type=int,
        default=DEFAULT_MAX_AGE_DAYS,
        help="Audit älter als N Tage ist fällig; 0 schaltet ab.",
    )
    sp.add_argument(
        "--max-audits",
        type=int,
        default=0,
        help="höchstens N fällige Server; der Rest ist deferred. 0 = alle.",
    )
    sp.add_argument("--format", choices=("text", "json", "names"), default="text")

    sr = sub.add_parser("record", help="auditierte Server in den Zustand übernehmen")
    common(sr)
    sr.add_argument(
        "--work-dir", type=Path, required=True, help="WORK_DIR von audit-portfolio.sh"
    )
    sr.add_argument(
        "--since",
        required=True,
        help="Start dieses Laufs (ISO); ältere Reports zählen nicht.",
    )
    sr.add_argument("--format", choices=("text", "json"), default="text")
    sr.add_argument("names", nargs="+")
    return p


def main(argv: list[str] | None = None, *, resolve: HeadResolver = remote_head) -> int:
    force_utf8_stdio()
    args = _build_parser().parse_args(argv)
    try:
        now = _parse_time(args.now) if args.now else datetime.now(UTC)
        if not (args.catalog_dir / "MANIFEST.txt").is_file():
            raise UsageError(f"{args.catalog_dir}: kein Katalog (MANIFEST.txt fehlt).")
        catalog = hash_catalog(args.catalog_dir)
        servers = load_portfolio(args.portfolio)
        state = load_state(args.state)

        if args.cmd == "plan":
            result = plan(
                servers,
                state,
                catalog=catalog,
                now=now,
                max_age_days=args.max_age_days,
                max_audits=args.max_audits,
                resolve=resolve,
            )
            if args.format == "json":
                print(json.dumps(result, indent=2, ensure_ascii=False))
            elif args.format == "names":
                for r in result["servers"]:
                    if r["status"] == "due":
                        print(r["name"])
            else:
                print(render_plan_text(result))
            return 1 if result["counts"]["unreachable"] else 0

        since = _parse_time(args.since)
        result = record(
            args.names,
            servers,
            state,
            work_dir=args.work_dir,
            since=since,
            catalog=catalog,
            now=now,
        )
        if result["recorded"]:
            save_state(args.state, state)
        if args.format == "json":
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(render_record_text(result))
        return 1 if result["missing"] else 0
    except UsageError as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
