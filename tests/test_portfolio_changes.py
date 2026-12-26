"""Tests für die Änderungserkennung des Portfolio-Laufs.

Die Tests, auf die es ankommt, sind die über die Zustände, die NICHT «aktuell»
sind: `test_an_unreachable_repo_is_never_current`,
`test_the_budget_cap_names_what_it_defers` und
`test_record_refuses_a_report_from_an_earlier_run`. Jeder von ihnen hält eine
Stelle fest, an der die naheliegende Implementierung «nichts zu tun» meldet,
obwohl sie nur nicht hingesehen hat.
"""

from __future__ import annotations

import fnmatch
import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest

from tools.audit_init import hash_catalog, make_run_id
from tools.portfolio_changes import (
    UsageError,
    load_state,
    main,
    plan,
    profile_hash,
    record,
    remote_head,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 26, 3, 0, tzinfo=UTC)
SHA_A = "a" * 40
SHA_B = "b" * 40
CATALOG = "c" * 64

PROFILE = {
    "transport": "stdio-only",
    "mcp_spec_version": "2026-07-28",
    "write_capable": False,
}


def _server(
    name: str = "foo-mcp", repo: str = "https://example.invalid/foo-mcp", **profile
):
    return {"name": name, "repo": repo, "profile": {**PROFILE, **profile}}


def _entry(
    server: dict,
    *,
    sha: str = SHA_A,
    catalog: str = CATALOG,
    audited_at: str = "2026-12-01T03:00:00+00:00",
) -> dict:
    return {
        "repo": server["repo"],
        "target_sha": sha,
        "catalog_hash": catalog,
        "profile_hash": profile_hash(server["profile"]),
        "mcp_spec_version": server["profile"]["mcp_spec_version"],
        "audited_at": audited_at,
    }


def _plan(servers, entries=None, *, heads=None, **kw):
    state = {"schema": 1, "servers": entries or {}}
    heads = heads if heads is not None else {s["repo"]: SHA_A for s in servers}
    return plan(
        servers,
        state,
        catalog=kw.pop("catalog", CATALOG),
        now=NOW,
        resolve=heads.get,
        **kw,
    )


def _row(result, name="foo-mcp"):
    return next(r for r in result["servers"] if r["name"] == name)


# --- plan: die Auslöser ------------------------------------------------------


def test_a_server_without_state_is_new():
    r = _row(_plan([_server()]))
    assert (r["status"], r["reasons"]) == ("due", ["new"])


def test_an_unchanged_server_is_current():
    s = _server()
    r = _row(_plan([s], {"foo-mcp": _entry(s)}))
    assert (r["status"], r["reasons"]) == ("current", [])


def test_a_moved_head_is_due():
    s = _server()
    r = _row(_plan([s], {"foo-mcp": _entry(s)}, heads={s["repo"]: SHA_B}))
    assert (r["status"], r["reasons"]) == ("due", ["head"])


def test_a_changed_catalog_is_due():
    s = _server()
    r = _row(_plan([s], {"foo-mcp": _entry(s)}, catalog="d" * 64))
    assert r["reasons"] == ["catalog"]


def test_a_spec_migration_is_its_own_reason_and_not_also_profile():
    """§5e: Der Wechsel der Baseline tauscht die Katalogmenge aus. Er ist auch
    eine Profiländerung — beide zu melden hiesse, einen Auslöser doppelt zu
    zählen."""
    old = _server(mcp_spec_version="2025-11-25")
    new = _server(mcp_spec_version="2026-07-28")
    r = _row(_plan([new], {"foo-mcp": _entry(old)}))
    assert r["reasons"] == ["spec"]


def test_another_profile_change_is_due():
    old = _server()
    new = _server(write_capable=True)
    r = _row(_plan([new], {"foo-mcp": _entry(old)}))
    assert r["reasons"] == ["profile"]


def test_profile_key_order_is_not_a_change():
    s = _server()
    reordered = {
        "name": s["name"],
        "repo": s["repo"],
        "profile": dict(reversed(list(s["profile"].items()))),
    }
    assert profile_hash(reordered["profile"]) == profile_hash(s["profile"])


def test_an_old_audit_is_due_even_with_an_unchanged_head():
    """Upstream-Drift: Die Quelle bewegt sich ohne Commit im Server-Repo."""
    s = _server()
    entry = _entry(s, audited_at="2026-08-01T03:00:00+00:00")
    assert _row(_plan([s], {"foo-mcp": entry}))["reasons"] == ["age"]
    assert _row(_plan([s], {"foo-mcp": entry}, max_age_days=0))["status"] == "current"


def test_reasons_are_reported_in_a_fixed_order():
    s = _server()
    entry = _entry(s, catalog="d" * 64, audited_at="2026-01-01T00:00:00+00:00")
    r = _row(_plan([s], {"foo-mcp": entry}, heads={s["repo"]: SHA_B}))
    assert r["reasons"] == ["head", "catalog", "age"]


# --- plan: was nicht «aktuell» ist --------------------------------------------


def test_an_unreachable_repo_is_never_current():
    s = _server()
    result = _plan([s], {"foo-mcp": _entry(s)}, heads={})
    assert _row(result)["status"] == "unreachable"
    assert result["counts"]["current"] == 0


def test_the_budget_cap_names_what_it_defers():
    servers = [_server(f"s{i}-mcp", f"https://example.invalid/s{i}") for i in range(5)]
    result = _plan(servers, max_audits=2)
    assert result["counts"] == {"due": 2, "deferred": 3, "current": 0, "unreachable": 0}
    assert len(result["servers"]) == 5


def test_the_oldest_verdict_goes_first_under_the_cap():
    a, b, c = (
        _server(n, f"https://example.invalid/{n}") for n in ("a-mcp", "b-mcp", "c-mcp")
    )
    entries = {
        "a-mcp": _entry(a, audited_at="2026-12-20T00:00:00+00:00"),
        "b-mcp": _entry(b, audited_at="2026-12-01T00:00:00+00:00"),
    }
    heads = {s["repo"]: SHA_B for s in (a, b, c)}
    result = _plan([a, b, c], entries, heads=heads, max_audits=2)
    due = [r["name"] for r in result["servers"] if r["status"] == "due"]
    assert due == ["c-mcp", "b-mcp"]  # nie auditiert, dann das ältere Audit


def test_audit_age_is_compared_as_time_not_as_text():
    a = _server("a-mcp", "https://example.invalid/a")
    b = _server("b-mcp", "https://example.invalid/b")
    entries = {
        "a-mcp": _entry(a, audited_at="2026-12-20T08:00:00+00:00"),
        "b-mcp": _entry(b, audited_at="2026-12-20T09:00:00+02:00"),  # 07:00 UTC
    }
    heads = {s["repo"]: SHA_B for s in (a, b)}
    result = _plan([a, b], entries, heads=heads, max_audits=1)
    assert [r["name"] for r in result["servers"] if r["status"] == "due"] == ["b-mcp"]


def test_nested_servers_share_one_remote_call():
    calls: list[str] = []

    def resolve(repo):
        calls.append(repo)
        return SHA_A

    repo = "https://example.invalid/parlament-mcp"
    servers = [_server("parlament-mcp", repo), _server("openparldata-mcp", repo)]
    plan(
        servers, {"schema": 1, "servers": {}}, catalog=CATALOG, now=NOW, resolve=resolve
    )
    assert calls == [repo]


# --- remote_head gegen ein echtes Git ------------------------------------------


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


@pytest.fixture
def origin(tmp_path: Path) -> Path:
    repo = tmp_path / "origin"
    repo.mkdir()
    _git("init", "-q", "-b", "master", cwd=repo)
    (repo / "README.md").write_text("x\n", encoding="utf-8")
    _git("add", ".", cwd=repo)
    _git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=repo)
    return repo


def test_remote_head_follows_the_default_branch_whatever_its_name(origin: Path):
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=origin,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert remote_head(str(origin)) == head


def test_remote_head_of_a_missing_repo_is_none(tmp_path: Path):
    assert remote_head(str(tmp_path / "nope")) is None


# --- record --------------------------------------------------------------------


def _make_audit(
    work_dir: Path,
    name: str,
    *,
    started: str,
    report: str = "# Report\n",
    sha: str | None = SHA_B,
    findings: int = 2,
) -> Path:
    run = work_dir / name / "audits" / f"{started[:10]}T030000-Z-{name}"
    (run / "findings").mkdir(parents=True)
    meta = {
        "audit_meta": {
            "server_name": name,
            "run_id": run.name,
            "started_at": started,
            "catalog_hash": CATALOG,
        }
    }
    if sha:
        meta["audit_meta"]["target_sha"] = sha
    (run / "audit-meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (run / "audit-report.md").write_text(report, encoding="utf-8")
    for i in range(findings):
        (run / "findings" / f"SEC-00{i}.md").write_text("finding\n", encoding="utf-8")
    return run


SINCE = datetime(2026, 12, 26, 2, 0, tzinfo=UTC)


def test_record_takes_sha_and_catalog_from_what_was_measured(tmp_path: Path):
    s = _server()
    _make_audit(tmp_path, "foo-mcp", started="2026-12-26T03:00:00+00:00")
    state = {"schema": 1, "servers": {}}
    result = record(
        ["foo-mcp"],
        [s],
        state,
        work_dir=tmp_path,
        since=SINCE,
        catalog="other",
        now=NOW,
    )
    entry = state["servers"]["foo-mcp"]
    assert result["missing"] == []
    assert (entry["target_sha"], entry["sha_source"], entry["catalog_hash"]) == (
        SHA_B,
        "audit-meta",
        CATALOG,
    )
    assert entry["findings"] == 2
    # Was record schreibt, liest plan als «aktuell».
    assert (
        _row(_plan([s], state["servers"], heads={s["repo"]: SHA_B}))["status"]
        == "current"
    )


def test_record_refuses_a_report_from_an_earlier_run(tmp_path: Path):
    s = _server()
    _make_audit(tmp_path, "foo-mcp", started="2026-12-19T03:00:00+00:00")
    state = {"schema": 1, "servers": {}}
    result = record(
        ["foo-mcp"],
        [s],
        state,
        work_dir=tmp_path,
        since=SINCE,
        catalog=CATALOG,
        now=NOW,
    )
    assert state["servers"] == {}
    assert [m["name"] for m in result["missing"]] == ["foo-mcp"]


def test_record_refuses_an_empty_report(tmp_path: Path):
    s = _server()
    _make_audit(tmp_path, "foo-mcp", started="2026-12-26T03:00:00+00:00", report="  \n")
    result = record(
        ["foo-mcp"],
        [s],
        {"schema": 1, "servers": {}},
        work_dir=tmp_path,
        since=SINCE,
        catalog=CATALOG,
        now=NOW,
    )
    assert result["recorded"] == []


def test_record_names_the_checkout_when_audit_meta_has_no_sha(
    tmp_path: Path, origin: Path
):
    s = _server()
    work = tmp_path / "work"
    subprocess.run(
        ["git", "clone", "-q", str(origin), str(work / "foo-mcp")], check=True
    )
    _make_audit(work, "foo-mcp", started="2026-12-26T03:00:00+00:00", sha=None)
    state = {"schema": 1, "servers": {}}
    record(
        ["foo-mcp"], [s], state, work_dir=work, since=SINCE, catalog=CATALOG, now=NOW
    )
    assert state["servers"]["foo-mcp"]["sha_source"] == "checkout"
    assert re.fullmatch(r"[0-9a-f]{40}", state["servers"]["foo-mcp"]["target_sha"])


# --- CLI -----------------------------------------------------------------------


def _write_portfolio(path: Path, servers: list[dict]) -> Path:
    yaml = pytest.importorskip("yaml")
    path.write_text(yaml.safe_dump({"servers": servers}), encoding="utf-8")
    return path


def test_cli_names_prints_only_due_servers_and_exits_1_on_unreachable(tmp_path, capsys):
    a = _server("a-mcp", "https://example.invalid/a")
    b = _server("b-mcp", "https://example.invalid/b")
    pf = _write_portfolio(tmp_path / "portfolio.yaml", [a, b])
    rc = main(
        [
            "plan",
            "--portfolio",
            str(pf),
            "--state",
            str(tmp_path / "s.json"),
            "--format",
            "names",
            "--now",
            NOW.isoformat(),
        ],
        resolve={a["repo"]: SHA_A}.get,
    )
    assert rc == 1
    assert capsys.readouterr().out.split() == ["a-mcp"]


def test_cli_record_then_plan_round_trip(tmp_path, capsys):
    s = _server()
    pf = _write_portfolio(tmp_path / "portfolio.yaml", [s])
    state = tmp_path / "audit-state.json"
    work = tmp_path / "work"
    run = _make_audit(work, "foo-mcp", started="2026-12-26T03:00:00+00:00")
    real_catalog = hash_catalog(REPO_ROOT / "checks")
    meta = json.loads((run / "audit-meta.json").read_text(encoding="utf-8"))
    meta["audit_meta"]["catalog_hash"] = real_catalog
    (run / "audit-meta.json").write_text(json.dumps(meta), encoding="utf-8")

    assert (
        main(
            [
                "record",
                "--portfolio",
                str(pf),
                "--state",
                str(state),
                "--work-dir",
                str(work),
                "--since",
                SINCE.isoformat(),
                "foo-mcp",
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert (
        main(
            [
                "plan",
                "--portfolio",
                str(pf),
                "--state",
                str(state),
                "--format",
                "json",
                "--now",
                NOW.isoformat(),
            ],
            resolve=lambda _r: SHA_B,
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["counts"]["current"] == 1


def test_cli_record_exits_1_and_keeps_state_when_nothing_was_audited(tmp_path, capsys):
    pf = _write_portfolio(tmp_path / "portfolio.yaml", [_server()])
    state = tmp_path / "audit-state.json"
    rc = main(
        [
            "record",
            "--portfolio",
            str(pf),
            "--state",
            str(state),
            "--work-dir",
            str(tmp_path),
            "--since",
            SINCE.isoformat(),
            "foo-mcp",
        ]
    )
    assert rc == 1
    assert not state.exists()


def test_an_unreadable_state_is_an_error_not_a_fresh_start(tmp_path):
    bad = tmp_path / "audit-state.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(UsageError):
        load_state(bad)


def test_duplicate_server_names_are_a_usage_error(tmp_path, capsys):
    pf = _write_portfolio(tmp_path / "portfolio.yaml", [_server(), _server()])
    rc = main(
        ["plan", "--portfolio", str(pf), "--state", str(tmp_path / "s.json")],
        resolve=lambda _r: SHA_A,
    )
    assert rc == 2


# --- audit-portfolio.sh findet die Lauf-Verzeichnisse von audit_init -----------


def test_the_shell_run_glob_matches_what_audit_init_creates():
    """Der Anlass: `"${TODAY}-*"` passte auf kein Verzeichnis, das
    `audit_init.py` anlegt (`…T030000-Z-…`). Jedes fertige Audit galt als
    `no-report`, und `--sync-back` lief nie."""
    script = (REPO_ROOT / "audit-portfolio.sh").read_text(encoding="utf-8")
    m = re.search(r'^RUN_GLOB="\$\{TODAY\}(?P<rest>[^"]*)"$', script, re.MULTILINE)
    assert m, "RUN_GLOB fehlt in audit-portfolio.sh"
    assert '-name "$RUN_GLOB"' in script
    assert '-name "${TODAY}-*"' not in script
    today = "2026-12-26"
    pattern = today + m.group("rest")
    run_id = make_run_id("foo-mcp", datetime(2026, 12, 26, 3, 0, 0, tzinfo=UTC))
    assert run_id.startswith(today)
    assert fnmatch.fnmatchcase(run_id, pattern)
    assert fnmatch.fnmatchcase(f"{today}-foo-mcp", pattern)  # ältere Läufe
    assert not fnmatch.fnmatchcase("2026-12-25T030000-Z-foo-mcp", pattern)
