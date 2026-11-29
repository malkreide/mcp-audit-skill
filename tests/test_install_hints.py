"""Kein Werkzeug dieses Repos rät zu einem `pip install` ohne Zielumgebung.

Das ist `OPS-006`, angewandt auf das Repo, das ihn geschrieben hat. Drei
Werkzeuge rieten bei fehlendem PyYAML zu `pip install pyyaml`
(`eval_applicability.py`, `validate_profile.py`, `verify_inventory.py`), zwei
Gates der Harness zu `pip install -r …` und `pip install ruff==…`, und
`audit-portfolio.sh` zu `pip install yq`. Ohne aktive venv landet jeder dieser
Befehle im System-Python.

Gelesen wird, was ein Werkzeug **ausgeben** kann: Zeichenketten im Quelltext,
ohne Docstrings und ohne Eingabedaten von Regex-Funktionen, dieselbe Einordnung
wie im cp1252-Sweep. In Shell-Skripten die Zeilen mit `echo` oder `printf`.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.path_utils import install_hint  # noqa: E402
from tools.sweeps.cp1252_sweep import ZIELUMGEBUNG, Datei, lies_baum  # noqa: E402

# Die Stelle nennt `pip install`, rät aber nicht dazu. Der Grund ist Pflicht.
AUSGENOMMEN = {
    ("tools/check_ruff_pin.py", "Workflows installieren mit"): (
        "beschreibt, wie die Workflows installieren"
    ),
    ("tools/gates/toolchain.py", "installieren mit `pip install -r`"): (
        "beschreibt, wie die Workflows installieren"
    ),
    ("tools/path_utils.py", "ohne uv: {ziel} -m pip install"): (
        "der Helfer selbst; {ziel} ist sys.executable"
    ),
}


def _python_dateien() -> list[Path]:
    dateien = [*REPO_ROOT.glob("*.py"), *REPO_ROOT.glob("tools/**/*.py")]
    dateien += REPO_ROOT.glob("skills/**/*.py")
    return sorted(p for p in dateien if "__pycache__" not in p.parts)


def _shell_dateien() -> list[Path]:
    muster = ("*.sh", "scripts/*.sh", "tools/**/*.sh", "skills/**/*.sh")
    return sorted({p for m in muster for p in REPO_ROOT.glob(m)})


def _texte(pfad: Path) -> list[tuple[int, str]]:
    baum = lies_baum(pfad)
    datei = Datei(baum)
    texte = []
    for knoten in ast.walk(baum):
        if isinstance(knoten, ast.JoinedStr):
            text = "".join(
                str(teil.value)
                if isinstance(teil, ast.Constant)
                else "{" + ast.unparse(teil.value) + "}"
                for teil in knoten.values
            )
        elif isinstance(knoten, ast.Constant) and isinstance(knoten.value, str):
            # Teil eines f-Strings (oben schon gelesen) oder Operand eines
            # Vergleichs (`"pip install" in zeile`): Das wird gesucht, nicht
            # ausgegeben.
            if isinstance(datei.eltern.get(knoten), ast.JoinedStr | ast.Compare):
                continue
            text = knoten.value
        else:
            continue
        if datei.klasse(knoten) == "kandidat":
            texte.append((knoten.lineno, text))
    return texte


def _blanke_raete() -> list[str]:
    gefunden = []
    for pfad in _python_dateien():
        rel = pfad.relative_to(REPO_ROOT).as_posix()
        for zeile_nr, text in _texte(pfad):
            for zeile in text.splitlines():
                if "pip install" not in zeile or ZIELUMGEBUNG.search(zeile):
                    continue
                if any(rel == d and m in zeile for d, m in AUSGENOMMEN):
                    continue
                gefunden.append(f"{rel}:{zeile_nr}: {zeile.strip()}")
    for pfad in _shell_dateien():
        rel = pfad.relative_to(REPO_ROOT).as_posix()
        for nr, zeile in enumerate(pfad.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\b(echo|printf)\b.*\bpip3? install\b", zeile):
                gefunden.append(f"{rel}:{nr}: {zeile.strip()}")
    return gefunden


def test_kein_werkzeug_raet_zu_pip_install_ohne_zielumgebung():
    assert _blanke_raete() == []


def test_die_suche_hat_etwas_gelesen():
    # Ein Glob, der nichts trifft, meldete sonst still «sauber».
    namen = {p.name for p in _python_dateien()}
    assert {"eval_applicability.py", "toolchain.py", "path_utils.py"} <= namen
    assert "audit-portfolio.sh" in {p.name for p in _shell_dateien()}


@pytest.mark.parametrize(("datei", "marke"), sorted(AUSGENOMMEN))
def test_jede_ausnahme_hat_noch_ihre_stelle(datei: str, marke: str):
    # Eine Ausnahme ohne Stelle nähme sonst die nächste, echte von der Prüfung aus.
    texte = [t for _, t in _texte(REPO_ROOT / datei)]
    assert any(marke in t for t in texte), f"{datei}: {marke!r} steht nicht mehr da"
    assert AUSGENOMMEN[(datei, marke)].strip()


def test_der_rat_nennt_das_laufende_python():
    rat = install_hint("pyyaml")
    erste, zweite = rat.splitlines()
    assert erste.startswith("uv pip install --python ")
    assert sys.executable in erste and sys.executable in zweite
    assert erste.endswith(" pyyaml") and zweite.endswith("-m pip install pyyaml")
