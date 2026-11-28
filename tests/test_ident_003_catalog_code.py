"""Fährt den Beispielcode aus `IDENT-003` Modus 3, statt ihn zu lesen.

Der Block spielt die Versions-Transformation aus `publish.yml` mit einem Tag
durch und hängt vorher einen zweiten Package-Eintrag an. Er belegt nur dann
etwas, wenn er zwei Dinge unterscheidet:

* die Form `.packages[].version`, die jeden Eintrag setzt: jede Zeile trägt
  die neue Version;
* die Form `.packages[0].version`, die bis #102 im Portfolio stand: die letzte
  Zeile behält die alte Version.

Der Block wird aus der Check-Datei gezogen, nicht nachgebaut. Ohne `jq` wird
übersprungen, weil das Beispiel ausdrücklich `jq` aus dem Workflow nachfährt.
"""

from __future__ import annotations

import json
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

IDENT_003 = REPO_ROOT / "checks" / "IDENT-003.md"
ALT = "0.23.0"
NEU = "1.2.3"

# Ein Manifest mit genau einem Package-Eintrag, wie im Portfolio üblich.
SERVER_JSON = {
    "name": "io.github.beispiel/ziel-mcp",
    "version": ALT,
    "packages": [
        {"registryType": "pypi", "identifier": "ziel-mcp", "version": ALT},
    ],
}

pytestmark = pytest.mark.skipif(
    shutil.which("jq") is None, reason="jq fehlt, das Beispiel fährt jq"
)


def _block() -> str:
    text = IDENT_003.read_text(encoding="utf-8")
    modus = re.split(r"\n#{2,3} ", text.split("### Modus 3")[1])[0]
    treffer = re.findall(r"```bash\n(.*?)```", modus, re.S)
    assert len(treffer) == 1, f"Modus 3: {len(treffer)} bash-Blöcke"
    return treffer[0]


def _versionen(tmp_path: Path, block: str) -> list[str]:
    (tmp_path / "server.json").write_text(
        json.dumps(SERVER_JSON, indent=2), encoding="utf-8", newline="\n"
    )
    skript = tmp_path / "modus3.sh"
    skript.write_text(block, encoding="utf-8", newline="\n")
    lauf = subprocess.run(
        [brauchbare_bash(), skript.as_posix()],
        cwd=tmp_path,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    assert lauf.returncode == 0, lauf.stderr
    assert lauf.stderr == "", lauf.stderr
    return re.findall(r'"version":\s*"([^"]*)"', lauf.stdout)


def test_das_beispiel_setzt_jeden_eintrag(tmp_path: Path):
    # Server-Objekt, Original-Eintrag, angehängter zweiter Eintrag.
    assert _versionen(tmp_path, _block()) == [NEU, NEU, NEU]


def test_gegenprobe_mit_packages_0_laesst_den_letzten_eintrag_alt(tmp_path: Path):
    block = _block()
    assert ".packages[].version = $v" in block
    alt_form = block.replace(".packages[].version", ".packages[0].version")
    assert _versionen(tmp_path, alt_form) == [NEU, NEU, ALT]
