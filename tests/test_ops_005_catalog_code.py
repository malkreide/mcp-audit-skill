"""Fährt den Beispielcode aus `OPS-005`, statt ihn zu lesen.

Zwei Stellen, an denen der Katalog Code zum Kopieren anbietet:

* **Modus 1, die Suche nach Pipes ohne `pipefail`.** Die frühere Fassung war
  `grep -nE "^\\s+run:.*\\|"`. Im Portfolio-Checkout vom 2026-11-22 traf sie 342
  Zeilen, alle ein blankes `run: |`, und keine Pipe. Die `curl … | tar`-Zeile
  in `amtsblatt-mcp` (`publish.yml`, Stand 9fe4a6d) stand in einem mehrzeiligen
  Block und blieb unsichtbar.
* **Modus 5, die Testvorlage `tests/test_gates_cp1252.py`.** Sie wird in Repos
  mit `line-length` 88, 100, 110 und 120 kopiert und muss dort überall
  formatgerecht sein. Sonst erzeugt der Katalog genau den Bruch, den die fünfte
  Ausprägung von `OPS-005` beschreibt.

Die Blöcke werden aus der Check-Datei gezogen, nicht nachgebaut.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.suites.mcp_data_source_probe.references import (  # noqa: E402
    brauchbare_bash,
)

OPS_005 = REPO_ROOT / "checks" / "OPS-005.md"
BREITEN = (88, 100, 110, 120)

# Ein Workflow mit jedem Fall, den die Suche unterscheiden muss. Die Kommentare
# am Zeilenende sind YAML-Kommentare im Fixture, nicht Teil der Befehle.
WORKFLOW = """\
jobs:
  a:
    steps:
      - name: Herunterladen
        run: |
          echo start
          curl -L "https://x/$(uname -s | tr a b).tgz" | tar xz
      - run: pytest | tail -4
      - name: Text, kein Befehl
        run: |
          echo "| Tabelle | ok |" >> "$GITHUB_STEP_SUMMARY"
          jq '.version = $v | .packages[].version = $v' server.json
          a || b
          # ein Kommentar | mit Pipe
          python - <<'PY'
          print({1} | {2})
          PY
          echo nach-heredoc | wc -l
      - name: Gedeckt
        run: |
          set -euo pipefail
          gedeckt | pipe
      - run: >
          gefaltet | pipe
"""
ERWARTET = {
    7: 'curl -L "https://x/$(uname -s | tr a b).tgz" | tar xz',
    8: "pytest | tail -4",
    18: "echo nach-heredoc | wc -l",
    24: "gefaltet | pipe",
}


def _modus(nummer: int) -> str:
    text = OPS_005.read_text(encoding="utf-8")
    return re.split(r"\n#{2,3} ", text.split(f"### Modus {nummer}")[1])[0]


def _block(nummer: int, sprache: str, marke: str) -> str:
    treffer = [
        b
        for b in re.findall(rf"```{sprache}\n(.*?)```", _modus(nummer), re.S)
        if marke in b
    ]
    assert len(treffer) == 1, f"Modus {nummer}: {len(treffer)} Blöcke mit {marke!r}"
    return treffer[0]


def _kandidaten(tmp_path: Path, workflow: str) -> dict[int, str]:
    repo = tmp_path / "ziel-mcp"
    ziel = repo / ".github" / "workflows" / "ci.yml"
    ziel.parent.mkdir(parents=True)
    ziel.write_text(workflow, encoding="utf-8", newline="\n")
    skript = tmp_path / "pipes.sh"
    skript.write_text(_block(1, "bash", "KANDIDAT"), encoding="utf-8", newline="\n")
    lauf = subprocess.run(
        [brauchbare_bash(), skript.as_posix()],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    assert lauf.stderr == "", lauf.stderr
    gefunden = {}
    for zeile in lauf.stdout.splitlines():
        m = re.fullmatch(r"KANDIDAT \.github/workflows/ci\.yml:(\d+): (.*)", zeile)
        if m:
            gefunden[int(m[1])] = m[2]
    return gefunden


def test_die_suche_findet_die_pipes_in_mehrzeiligen_bloecken(tmp_path: Path):
    assert _kandidaten(tmp_path, WORKFLOW) == ERWARTET


def test_ein_blankes_run_ist_kein_kandidat(tmp_path: Path):
    ohne_pipe = "jobs:\n  a:\n    steps:\n      - run: |\n          echo ok\n"
    assert _kandidaten(tmp_path, ohne_pipe) == {}


def test_die_alte_suche_haette_nur_run_zeilen_getroffen():
    # Die Gegenprobe zum Anlass: Das frühere Muster gegen dasselbe Fixture. Es
    # trifft nur die Zeilen, die einen Block einleiten, und `- run: …` gar nicht,
    # weil vor `run:` ein Bindestrich steht.
    alt = re.compile(r"^\s+run:.*\|")
    treffer = [z.strip() for z in WORKFLOW.splitlines() if alt.search(z)]
    assert treffer == ["run: |", "run: |", "run: |"]


@pytest.mark.parametrize("breite", BREITEN)
def test_die_testvorlage_ist_bei_jeder_portfolio_breite_formatgerecht(
    tmp_path: Path, breite: int
):
    ruff = shutil.which("ruff")
    # FAIL statt skip: «nicht gelaufen» als «bestanden» zu melden ist die eine
    # Auskunft, die schlimmer ist als keine.
    assert ruff, "ruff liegt nicht auf dem PATH — diese Prüfung kann nicht laufen"
    datei = tmp_path / "test_gates_cp1252.py"
    vorlage = _block(5, "python", "test_gates_cp1252")
    datei.write_text(vorlage, encoding="utf-8", newline="\n")
    befehl = [ruff, "format", "--isolated", "--check", "--line-length", str(breite)]
    lauf = subprocess.run(
        [*befehl, datei.name],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr


# Die python3-Suche aus Modus 5, in der Fassung bis 2026-11-29: feste Dateinamen.
PYTHON3_ALT = (
    'grep -nwE "python3" .pre-commit-config.yaml .claude/hooks/*.sh README*.md '
    "CONTRIBUTING*.md CLAUDE.md 2>/dev/null\n"
)

# Ein Repo ohne .pre-commit-config.yaml, CONTRIBUTING*.md und CLAUDE.md, je
# einmal ohne und einmal mit Treffer.
OHNE_TREFFER = {"README.md": "python scripts/a.py\n", "pyproject.toml": "x = 1\n"}
MIT_TREFFER = {**OHNE_TREFFER, ".claude/hooks/pre.sh": "python3 scripts/b.py\n"}


def _python3_suche(tmp_path: Path, dateien: dict[str, str], suche: str) -> int:
    git = shutil.which("git")
    assert git, "git liegt nicht auf dem PATH — diese Prüfung kann nicht laufen"
    repo = tmp_path / "ziel-mcp"
    for name, inhalt in dateien.items():
        ziel = repo / name
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8", newline="\n")
    for befehl in (["init", "-q"], ["add", "-A"]):
        subprocess.run([git, *befehl], cwd=repo, check=True, capture_output=True)
    skript = tmp_path / "python3.sh"
    skript.write_text(suche, encoding="utf-8", newline="\n")
    lauf = subprocess.run(
        [brauchbare_bash(), skript.as_posix()],
        cwd=repo,
        capture_output=True,
        timeout=60,
    )
    return lauf.returncode


@pytest.mark.parametrize(("dateien", "soll"), [(OHNE_TREFFER, 1), (MIT_TREFFER, 0)])
def test_die_python3_suche_endet_nicht_an_einer_fehlenden_datei(
    tmp_path: Path, dateien: dict[str, str], soll: int
):
    suche = _block(5, "bash", "python3 unter Windows")
    assert _python3_suche(tmp_path, dateien, suche) == soll


@pytest.mark.parametrize("dateien", [OHNE_TREFFER, MIT_TREFFER])
def test_die_alte_python3_suche_endete_mit_2(tmp_path: Path, dateien: dict[str, str]):
    # Gegenprobe: Die frühere Fassung endet in beiden Fällen mit 2, auch beim
    # Treffer. Ihr Exit-Code sagte in diesem Repo also nichts.
    assert _python3_suche(tmp_path, dateien, PYTHON3_ALT) == 2


def test_die_schleife_liest_die_quellen_der_testvorlage():
    vorlage = _block(5, "python", "test_gates_cp1252")
    quellen = re.search(r"QUELLEN = \[(.*?)\]", vorlage, re.S)
    assert quellen, "QUELLEN fehlt in der Testvorlage"
    erwartet = re.findall(r'"([^"]+)"', quellen[1])
    schleife = _block(5, "bash", "PYTHONIOENCODING")
    for quelle in erwartet:
        assert quelle in schleife, f"die Schleife liest {quelle} nicht"
