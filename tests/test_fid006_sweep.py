"""`fid006_sweep.py` bricht unter cp1252 nicht an den eigenen Funden ab.

Der Sweep gibt Feldnamen und Bedingungen aus dem Quelltext der geprüften Repos
aus. Mit `ensure_ascii=False` landete ein Zeichen ausserhalb von cp1252 als
solches in `print`, und unter Windows mit umgeleiteter Ausgabe (Pipe, Datei,
Agent) endete der Lauf mit `UnicodeEncodeError`: am Fund, nicht an einem Fehler.
Das ist `OPS-005`, siebte Ausprägung, an einem Werkzeug dieses Repos.

Nur das Verhalten unter cp1252; keine Abdeckung der Analyse selbst.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SWEEP = REPO_ROOT / "tools" / "sweeps" / "fid006_sweep.py"

#: Den Pfeil U+2192 gibt es in cp1252 nicht; «ö» und «ß» schon.
SCHLUESSEL = "Größe" + chr(0x2192) + "Wert"


def test_ein_fund_ausserhalb_von_cp1252_bricht_den_lauf_nicht_ab(tmp_path: Path):
    quelle = tmp_path / "ziel-mcp" / "src" / "ziel" / "client.py"
    quelle.parent.mkdir(parents=True)
    quelle.write_text(
        f"def hole(resp):\n    daten = resp.json()\n    return daten[{SCHLUESSEL!r}]\n",
        encoding="utf-8",
    )
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    lauf = subprocess.run(
        [sys.executable, str(SWEEP), str(tmp_path)],
        env=env,
        capture_output=True,
        encoding="cp1252",
        errors="replace",
        timeout=60,
    )
    assert "Traceback" not in lauf.stderr, lauf.stderr
    assert lauf.returncode == 0, lauf.stderr
    # Der Fund ist da und unverändert: Die Ausgabe bleibt gültiges JSON.
    ergebnis = json.loads(lauf.stdout)["ziel-mcp"]
    assert SCHLUESSEL in ergebnis["B_keys"]
    assert SCHLUESSEL in ergebnis["B_mixed_case"]
