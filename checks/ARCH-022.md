---
id: ARCH-022
title: "Die Versionsquelle importiert das Paket-Root nicht"
category: ARCH
severity: medium
applies_when: 'always'
adoption: advisory
pdf_ref: "Custom (Portfolio-Fundstücke i14y-mcp / bag-health-mcp, 2026-08-03)"
evidence_required: 2
---

# ARCH-022 — Die Version kommt aus einem eigenen Modul, nicht aus dem Root

## Description

`IDENT-002` sagt, **woher** die Version kommt: aus den Paket-Metadaten, nicht aus einem Literal. Dieser Check betrifft die Frage danach — **wo** dieser Wert steht und wer ihn holen darf, ohne einen Zyklus zu bauen.

**Der Fall** (`i14y-mcp`): Das Submodul `client` braucht die Version für seinen User-Agent (`IDENT-001`). Es holt sie so:

```python
# src/i14y_mcp/client.py
from i14y_mcp import __version__          # aus dem Paket-Root
```

Das Paket-Root sieht so aus:

```python
# src/i14y_mcp/__init__.py
__version__ = _distribution_version("i14y-mcp")
from .server import mcp                   # und server importiert client
```

Damit läuft der Import im Kreis: Root → `server` → `client` → Root. Dass es trotzdem funktioniert, hängt an einer einzigen Eigenschaft dieser Datei — dass `__version__` **oberhalb** von `from .server import mcp` steht. Beim Rückgriff aus `client` ist das Root-Modul erst halb initialisiert; gefunden wird nur, was bis dahin zugewiesen wurde.

> Die Version aus einem halb initialisierten Root zu ziehen hält, bis jemand zwei Zeilen umsortiert.

Und das Umsortieren ist genau die Art Änderung, die durch jedes Review geht: Importe nach oben, Zuweisungen nach unten — die Konvention, die fast jeder Formatierer und fast jede Stilfibel nahelegt. Der Zyklus bricht dann sofort und vollständig, mit einem `ImportError`, der auf `client.py` zeigt und nichts über seine Ursache sagt.

Am 2026-12-26 trug von 42 veröffentlichten Servern noch einer die Form: `seco-labor-mcp`. `i14y-mcp` liest inzwischen aus einem Blattmodul.

### Die Lösung ist ein eigenes Modul

```python
# src/i14y_mcp/_version.py — importiert nichts aus dem eigenen Paket
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _distribution_version

try:
    __version__ = _distribution_version("i14y-mcp")
except PackageNotFoundError:
    __version__ = "0.0.0+source"
```

Root und Submodule lesen beide von dort:

```python
# src/i14y_mcp/__init__.py
from ._version import __version__

# src/i14y_mcp/client.py
from ._version import __version__
```

`_version.py` ist ein **Blatt** im Importgraphen: Es importiert nichts aus dem eigenen Paket, also kann kein Pfad durch es hindurch zurückführen. Damit ist die Reihenfolge der Zeilen im Root keine tragende Eigenschaft mehr, sondern wieder das, wonach sie aussieht — Formatierung.

Das ist auch der Unterschied zu `IDENT-002`. Dessen Kriterium «Versionsblock steht **vor** den Submodul-Importen» beschreibt, wie man mit dem Zyklus lebt. Dieser Check entfernt ihn.

### Wie man den Zyklus nachweist — und wie nicht

Der Zyklus braucht zwei Kanten: Ein Submodul liest `__version__` aus dem Root, **und** das Root importiert ein eigenes Submodul. Beide stehen im Quelltext (Modus 1). Ob die Zeilenreihenfolge im Root dabei trägt, zeigt ein Lauf mit vertauschten Zeilen (Modus 2).

**Ein Lauf am unveränderten Paket zeigt es nicht, egal wie man ihn anordnet.** Die erste Fassung dieses Checks verlangte eine Doppelmessung: KALT (`import pkg.client`) gegen WARM (`import pkg`, dann `pkg.client`), jeweils im frischen Interpreter. Scheitere KALT und gelinge WARM, sei das ein echter Zyklus. Das ist falsch, weil beide dasselbe tun: Python führt vor `pkg.client` immer zuerst `pkg/__init__.py` aus. Einen kalten Weg am Root vorbei gibt es nicht, auch nicht für ein Konsolen-Skript auf `pkg.server:main`.

Gemessen am 2026-12-26:

| Messung | Ergebnis |
|---|---|
| KALT gegen WARM, alle 287 Submodule von 42 veröffentlichten Servern | 0 Widersprüche beim Import |
| Negativbeispiel unten mit vertauschten Zeilen, Python 3.11, 3.12, 3.13 | KALT **und** WARM scheitern |
| `seco-labor-mcp`, Zeilen im Root vertauscht | KALT **und** WARM scheitern |

Der alte Auswertungsschlüssel las «beide scheitern» als kaputten Aufbau. Er hätte also genau den Fall verworfen, für den es den Check gibt.

### Positivbeispiel

```
src/pkg/
├── __init__.py     from ._version import __version__
│                   from .server import mcp
├── _version.py     importiert nur importlib.metadata      ← Blatt
├── server.py       from ._version import __version__
└── client.py       from ._version import __version__
```

Die Zeilenreihenfolge im Root trägt nichts: Vertauscht man sie, gelingt der Import weiterhin.

Ebenfalls in Ordnung ist ein Root, das **selbst** das Blatt ist: Es ermittelt die Version und importiert nichts aus dem eigenen Paket. Submodule dürfen dann aus dem Root lesen, denn von dort führt keine Kante zurück. So gebaut waren am 2026-12-26 31 von 42 veröffentlichten Servern.

### Negativbeispiel

```
src/pkg/
├── __init__.py     __version__ = _distribution_version("pkg")   ← muss oben stehen
│                   from .server import mcp
├── server.py       from .client import Client
└── client.py       from pkg import __version__                  ← zurück ins Root
```

Der Import scheitert, sobald die beiden Zeilen im Root tauschen:

```
ImportError: cannot import name '__version__' from partially initialized
module 'pkg' (most likely due to a circular import)
```

Er scheitert auf jedem Weg, auch bei einem blossen `import pkg`. Solange die Zeilen richtig stehen, ist umgekehrt jeder Lauf grün — deshalb findet kein gewöhnlicher Test diese Abhängigkeit, bevor sie bricht.

## Verification

### Modus 1: code_review — gibt es beide Kanten?

```bash
# Kante 1: Submodule, die die Version aus dem eigenen Paket-Root lesen
grep -rnE --include='*.py' "from (\.+|<pkg>) import .*__version__" src/<pkg>/ \
  | grep -v "^src/<pkg>/__init__.py"

# Kante 2: Importiert das Root eigene Submodule?
grep -nE "^(from (\.|<pkg>[. ])|import <pkg>\.)" src/<pkg>/__init__.py
```

| Kante 1 | Kante 2 | Bedeutung |
|---|---|---|
| Treffer | Treffer ausser dem Versionsmodul | **Befund.** Zyklus, unabhängig davon, ob er heute zuschlägt. Weiter mit Modus 2 |
| Treffer | kein Treffer, oder nur das Versionsmodul | Kein Zyklus: Das Root ist selbst ein Blatt |
| kein Treffer | beliebig | Kein Versionszyklus |

Die Treffer von Kante 1 lesen, nicht nur zählen. Ein mehrzeiliger Import in Klammern (`from . import (`) fällt durch das Muster; dafür `grep -rnE -A8 "from (\.+|<pkg>) import \(" src/<pkg>/`.

Gibt es ein eigenes Versionsmodul, muss es ein Blatt sein:

```bash
ls src/<pkg>/_version.py 2>/dev/null && grep -nE "^from|^import" src/<pkg>/_version.py
```

`_version.py` darf nichts aus dem eigenen Paket importieren. Ein `from .settings import ...` darin baut den Zyklus an derselben Stelle neu auf.

### Modus 2: runtime_test — trägt die Zeilenreihenfolge?

Nur nötig, wenn Modus 1 beide Kanten findet. Gemessen wird an einer Kopie, das Repo bleibt unberührt.

```bash
PKG=<pkg>; K=$(mktemp -d); cp -r "src/$PKG" "$K/"

# Kontrolle: die unveränderte Kopie muss sich importieren lassen
PYTHONPATH="$K" python -c "import $PKG; print($PKG.__file__)"
echo "unveraendert_exit=$?"      # 0, und der Pfad liegt in $K

# Jetzt in $K/$PKG/__init__.py die eigenen Importe (from .server import …)
# ÜBER die Zuweisung von __version__ setzen. Dann erneut:
PYTHONPATH="$K" python -c "import $PKG; print($PKG.__file__)"
echo "vertauscht_exit=$?"
```

- **unverändert 0, vertauscht ungleich 0**, mit `cannot import name '__version__' from partially initialized module` (Python 3.13 formuliert es teils anders) — die Reihenfolge trägt. Befund bestätigt.
- **beide 0** — die Reihenfolge trägt nicht; Modus 1 noch einmal lesen.
- **unverändert ungleich 0** — der Aufbau ist kaputt, nichts gemessen. Dasselbe gilt, wenn der Pfad nicht in `$K` liegt: Dann lief das installierte Paket.

**Beide Exit-Codes gehören in die Evidenz.** Im Portfolio trennt die Probe sauber: Von den sechs Servern, deren Root mehr als das Versionsmodul importiert, scheiterte nur `seco-labor-mcp`, der einzige mit beiden Kanten.

### Modus 3: config_check — hält ein Test die Struktur fest?

```bash
grep -rnE "_version|__version__" tests/ | head
```

Ein Test, der das Paket nur importiert, hält diese Eigenschaft nicht fest: Er ist grün, solange die Zeilen richtig stehen. Festgehalten ist sie, wenn ein Test eine der beiden Kanten verbietet, etwa indem er in den Submodulen nach dem Import aus dem Root sucht.

## Pass Criteria

- [ ] Die Versionsquelle ist ein **Blatt**: ein eigenes Modul (`_version.py` o. ä.) oder ein Root, das **nichts** aus dem eigenen Paket importiert
- [ ] Importiert das Root eigene Submodule (über das Versionsmodul hinaus), liest **kein** Submodul `__version__` aus dem Root
- [ ] Gibt es ein eigenes Versionsmodul, liest auch das Root die Version von dort, statt sie selbst zu ermitteln
- [ ] Die Korrektheit hängt **nicht** an der Reihenfolge der Zeilen in `__init__.py`
- [ ] Beide Kanten aus Modus 1 wurden gesucht, und **beide** Ergebnisse stehen in der Evidenz
- [ ] Bei zwei Treffern wurde die Reihenfolge an einer Kopie vertauscht, mit Exit-Code vor **und** nach dem Tausch
- [ ] Ein grüner Import des unveränderten Pakets wurde **nicht** als Beleg für «kein Zyklus» gewertet

## Common Failures

| Anti-Pattern | Risiko |
|---|---|
| Submodul liest `__version__` aus einem Root, das Submodule importiert | Zyklus. Hält nur, solange der Versionsblock oben steht |
| Korrektheit ruht auf der Zeilenreihenfolge in `__init__.py` | Die erste Import-Sortierung bricht den Server — eine Änderung, die jedes Review passiert |
| Grüner Import als Beleg gewertet | Bei richtiger Reihenfolge ist jeder Import grün, mit und ohne Zyklus |
| KALT gegen WARM gemessen | Python lädt das Root in beiden Fällen zuerst; die Messung kann den Unterschied nicht zeigen |
| «Beide scheitern» als kaputter Aufbau abgelegt | So sieht der ausgelöste Zyklus aus. Die Kontrolle ist die unveränderte Kopie, nicht ein zweiter Importweg |
| Rückgriff auf ein Root ohne eigene Importe als Zyklus gemeldet | Fehlalarm: Es fehlt die zweite Kante |
| `_version.py` importiert wieder aus dem Paket | Der Zyklus ist verschoben, nicht entfernt |

## Remediation

```diff
+ # src/pkg/_version.py  (neu — Blatt im Importgraphen)
+ from importlib.metadata import PackageNotFoundError
+ from importlib.metadata import version as _distribution_version
+
+ try:
+     __version__ = _distribution_version("<dist-name>")
+ except PackageNotFoundError:
+     __version__ = "0.0.0+source"
```

```diff
  # src/pkg/__init__.py
- __version__ = _distribution_version("<dist-name>")
+ from ._version import __version__
  from .server import mcp
```

```diff
  # src/pkg/client.py
- from pkg import __version__
+ from ._version import __version__
```

Danach Modus 2 erneut — und diesmal muss der Import auch mit vertauschten Zeilen gelingen. Ein Fix, der nur mit der alten Reihenfolge belegt ist, ist nicht belegt.

## Effort

S — Eine neue Datei und zwei geänderte Importzeilen. Die Zeit geht in die Vertauschprobe.

## References

- Portfolio-Fundstück `i14y-mcp` — `client` → Root → `server` → `client`; hielt allein durch die Zeilenreihenfolge im Root
- Portfolio-Fundstück `bag-health-mcp` — am 2026-08-03 als dieselbe Form geführt. In keiner der sechs PyPI-Versionen importiert das Root ein Submodul. Gemessen ist dort ein anderer Zyklus, zwischen `server`, `_tools` und `_health_indicators`, der die Version nicht berührt
- Portfolio-Durchgang 2026-12-26, 42 veröffentlichte Server: beide Kanten nur bei `seco-labor-mcp`; die Messung hinter dem Ersatz der Doppelmessung
- `IDENT-002` — woher die Version kommt (Metadaten statt Literal); dessen Kriterium «Versionsblock vor den Submodul-Importen» lebt mit dem Zyklus, dieser Check entfernt ihn
- `IDENT-001` — der User-Agent, für den das Submodul die Version überhaupt braucht
- `IDENT-007` — startet das publizierte Artefakt? Ein ausgelöster Zyklus bricht genau dort, beim Start des Konsolen-Skripts
- `OPS-005` — ein grüner Import ist keine Messung dieser Eigenschaft
