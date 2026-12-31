# Changelog

Alle wesentlichen Änderungen am Skill und am Check-Katalog werden hier dokumentiert.
Format orientiert sich an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).
Versionierung: [Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

Der Katalog bleibt bei 120 Checks. Neu ist ein Werkzeug, und `OBS-001` ist
korrigiert: Sein Pass-Pattern setzte das Fehlerflag nicht. Gefunden hat das
kein Audit, sondern ein Client, der nur das Flag liest (`mcpfs`). §5 feuert,
Fall c), siehe [`docs/re-audit-queue.md`](docs/re-audit-queue.md).

### Behoben — `OBS-001`, Pass- und Fail-Pattern waren beide falsch

**Das Pass-Pattern setzte das Flag nicht.** Modus 1 lehrte, einen
Ausführungsfehler als Dict `{"isError": True, "content": [...]}` zurückzugeben.
Unter `MCPServer` (SDK 2.x) kommt das als gewöhnliches Ergebnis an, mit
`isError: false`. Gemessen am 2026-12-10 mit einem echten Client an den 42
aktiven Servern des Portfolios, aus PyPI gestartet: Acht meldeten Upstream-Fehler
nur im Text (`amtsblatt`, `eth-library`, `news-monitor`, `register`, `srgssr`,
`swiss-culture`, `swiss-statistics`, `swiss-transport`). Das neue Pass-Pattern
wirft `ToolError`.

**Das Fail-Pattern beschrieb altes Verhalten.** Eine ungefangene Ausnahme wird
nicht zum JSON-RPC-Error, sondern zum Ergebnis mit `isError: true` und dem
Text `Error executing tool <name>: <Meldung>`. Das ist kein Fail dieses Checks
mehr; ob die Meldung Interna zeigt, prüft `OBS-002`.

**Modus 3 ist Pflicht.** Das Flag ist im Quelltext nicht zu sehen. Ein `pass`
nur aus Modus 1 ist nicht mehr zulässig. Modus 3 misst zweimal: provozierter
Fehler mit `isError: true` und Meldung, leere Suche mit `isError: false`. Drei
neue Pass-Kriterien, vier neue Zeilen unter Common Failures, die Remediation
wirft statt zurückzugeben und nennt den zentralen Weg über eine
`MCPServer`-Unterklasse.

Re-Audit: **feuert**, Fall c) bei einem `high`-Check, der `enforced` ist.

### Neu — `tools/probe_error_flag.py`

Startet einen Server über stdio, ruft ein Werkzeug über einen echten
`ClientSession` auf und vergleicht `isError` mit der Erwartung
(`--expect error|result`). Exit 0 = pass, 1 = fail, 3 = nicht gemessen (Server
startet nicht, Werkzeug fehlt, SDK fehlt, Zeitlimit), nach §2.6. Die JSON-Zeile
auf stdout ist die Evidenz, mit `error_like_keys` für Fehler, die im Ergebnis
statt am Flag stehen. `tests/test_probe_error_flag.py` fährt einen echten
Server mit jeder Fehlerform aus der Tabelle in `OBS-001`.

Die Tests haben eine Annahme widerlegt, die in der ersten Fassung stand:
Eine ungefangene Ausnahme verliert unter SDK 2.0.0 ihre Meldung **nicht**; sie
kommt genau wie ein `ToolError` an. Das Werkzeug urteilt deshalb nur am Flag
und führt den SDK-Präfix bloss als Evidenz.

### Neu — SKILL.md §2.8 «Client-Linse»

Was ein Client sieht, der nur das Flag liest, und wo die übrigen Lücken
desselben Laufs im Katalog liegen: `str`-Rückgaben auf `SDK-002`, fehlendes
`total`/`truncated` auf `FID-003`/`FID-006`, fehlende Resources auf
`ARCH-008`, die `params`-Form auf `ARCH-001`/`ARCH-002`, das nicht
installierbare sdist auf `IDENT-007`. §0.3 nennt das neue Werkzeug.

**Drei Kandidaten für neue Checks, keiner angelegt** — alle drei nach §2.5:

- *Fehlerflag zur Laufzeit:* ist die Korrektur von `OBS-001` (zweite Frage:
  richtige Sache, falscher Umfang der Verification).
- *Laufzeitbudget gegen die 5-s-Frist von `mcpfs`:* fragt `ARCH-014` schon,
  für Server mit Wiederholungspfad; dort steht die Frist jetzt als engster
  gemessener Wert. Für Server ohne Wiederholung bleibt die Lücke offen, weil
  die normale Latenz nicht gemessen ist.
- *`params`-Form:* kein falsches Verhalten, nur ein unbequemes; liegt auf
  `ARCH-001`/`ARCH-002`.

### Geändert — `ARCH-014`, die engste gemessene Client-Frist

Prosa im Abschnitt «Wie lange»: `mcpfs` bricht nach 5 s ab, das Portfolio
stand bei 10 bis 120 s. Kein neues Kriterium, das Pass-Kriterium «unter dem
Timeout des aufrufenden Clients» stand schon da. Re-Audit: feuert nicht.

### Neu — `tools/portfolio_changes.py`, Änderungserkennung für den Portfolio-Lauf

Ein Portfolio-Lauf fuhr jedes Mal jeden Server, auch die unveränderten. Das
kostete bei jedem Durchgang dasselbe und erzeugte neue LLM-Urteile über
denselben Code. `plan` bestimmt die fälligen Server und nennt den Auslöser
(`new`, `head`, `catalog`, `spec`, `profile`, `age`); `record` übernimmt nach dem
Lauf nur Server mit einem nicht-leeren Report aus diesem Lauf und liest SHA und
Katalog-Hash aus `audit-meta.json`. `unreachable` und `deferred` sind eigene
Zustände und nie «aktuell». Dazu eine Workflow-Vorlage für ein privates
Ops-Repo: [`examples/portfolio-audit.workflow.yml`](examples/portfolio-audit.workflow.yml).

### Behoben — `audit-portfolio.sh` fand seine eigenen Reports nicht

Das Skript suchte Lauf-Verzeichnisse mit `"${TODAY}-*"`. `tools/audit_init.py`
legt sie als `YYYY-MM-DDTHHMMSS-<offset>-<server>` an, mit `T` nach dem Datum.
Der Glob passte auf keines: Jedes fertige Audit galt als `no-report`, das
Überspringen bereits auditierter Server griff nie, und `--sync-back` lief nie.
Nachgestellt mit einem Stub statt `claude`: die alte Fassung meldet
`no audit-report.md found`, die neue `done`. Der Glob ist jetzt
`"${TODAY}[-T]*"`, und `tests/test_portfolio_changes.py` hält ihn gegen
`make_run_id()`.

### Behoben — `ARCH-022`, die Doppelmessung konnte den Zyklus nicht zeigen

Der Portfolio-Durchgang vom 2026-12-26 (42 Server aus PyPI, dazu ihre 285
Versionen) sollte klären, wie oft KALT und WARM einander widersprechen. Antwort:
nie, bei 287 Submodulen. Python führt vor `pkg.client` immer zuerst
`pkg/__init__.py` aus, beide Läufe tun also dasselbe. Beim ausgelösten Zyklus
scheitern beide, und genau das las der Check als «kaputter Aufbau».

- **Neues Verfahren:** zwei Kanten im Quelltext (Submodul liest aus dem Root,
  Root importiert Submodule), dann an einer Kopie die Zeilen vertauschen.
  Gemessen an den sechs Servern, deren Root eigene Module importiert: Nur
  `seco-labor-mcp`, der einzige mit beiden Kanten, bricht.
- **Kriterien enger:** Ein Root, das nichts aus dem eigenen Paket importiert,
  ist selbst ein Blatt. Die alte Fassung traf 31 Server ohne Zyklus.
- **Fundstück berichtigt:** `bag-health-mcp` trägt die Form in keiner seiner
  PyPI-Versionen.

### Behoben — `OBS-008`, Exit-Code und negative Kontrolle

Die offene Frage aus v2.1.0 ist beantwortet: Die Exakt-Regel erzeugt **keine**
Fehlalarme (21 Server mit JSON-Marker, 133 Versionen). Falsch war das Verfahren
darum herum:

- `</dev/null` mit erwartetem `exit=124` hätte 42 von 42 Servern als beendet
  gemeldet. Modus 1 hält die Eingabe jetzt offen; damit laufen alle 42 weiter.
- `--gibt-es-nicht` liess stderr bei 11 der 13 stummen Server leer. Die negative
  Kontrolle ist jetzt ein Schattenpaket und löst bei 42 von 42 aus.
- Gestartet wird das Konsolen-Skript; `python -m <pkg>` scheitert bei 30 von 42.
- `message` gilt neben `event` und `msg` als Meldungsfeld.

Beide Checks bleiben `advisory`. Bei `OBS-008` steht noch keiner der 28 Marker
im README, bei `ARCH-022` ist das neue Verfahren in keinem Audit gelaufen.
Re-Audit: feuert nicht, beide sind `medium`.

## [v3.4.0] — 2026-11-29 — Gelesen ist nicht gelaufen

Der Katalog bleibt bei 120 Checks, ohne neuen Check und ohne neues Werkzeug.
Der cp1252-Pilot in `amtsblatt-mcp` hat Suchen und Beispiele aus `OPS-005`
und `IDENT-003` gefahren, die bis dahin nur gelesen worden waren: Die
Pipe-Suche aus Modus 1 traf keine einzige Pipe, das `jq`-Muster übersah den
Versions-Sync in 41 Repos, und das Beispiel mit `.packages[0]` zeigte genau
den Fehler, den der Absatz darunter beschreibt. Dazu halten die eigenen
Werkzeuge `OPS-006` ein, und `scripts/build-skill.sh` ist gestrichen. §5
löst kein Re-Audit aus, siehe [`docs/re-audit-queue.md`](docs/re-audit-queue.md).

### Behoben — `OPS-005`, die `python3`-Suche endete an einer fehlenden Datei

Die Suche aus Modus 5 nannte fünf feste Dateien (`.pre-commit-config.yaml`,
`.claude/hooks/*.sh`, `README*.md`, `CONTRIBUTING*.md`, `CLAUDE.md`). Fehlt eine
davon, endet `grep` mit 2, und zwar auch bei einem Treffer; `2>/dev/null`
verbarg nur die Meldung. Aufgefallen im Re-Test gegen `amtsblatt-mcp` bei
9fe4a6d: Der Auditor konnte den ersten Lauf nicht als «kein Treffer» lesen und
musste ihn wiederholen. Jetzt `git grep` mit Pfadangaben: 0 bei Treffer, 1 ohne,
fehlende Dateien zählen nicht. Zwei neue Fälle in
`tests/test_ops_005_catalog_code.py` fahren die Suche in einem Repo ohne drei der
fünf Dateien, mit und ohne Treffer; die Gegenprobe hält fest, dass die alte
Fassung dort beide Male mit 2 endete. Re-Audit: feuert nicht (`advisory`).

### Geändert — `OPS-005`, Korrekturen aus dem cp1252-Pilot

Der Pilot in `amtsblatt-mcp` (#102, #103) und die Audit-Läufe vom 21. bis 24.11.
haben vier Stellen in `OPS-005` widerlegt oder überholt.

**Modus 1 sucht Pipes in den Befehlen, nicht in der Zeile `run: |`.** Das
Muster `grep -nE "^\s+run:.*\|"` traf im Portfolio-Checkout vom 22.11. 342
Zeilen in 44 Repos, alle ein blankes `run: |`, und keine Pipe. Die neue Suche
liest die Befehlszeilen der `run:`-Blöcke, auch mehrzeilige, und lässt `||`,
ein `|` in `'…'` (jq, sed), in `"…"` ohne `$(` und in Heredocs aus. Sie fand
106 Kandidaten in 43 Repos, 41 davon `curl … | tar` beim Herunterladen von
`mcp-publisher`, darunter die Zeile in `amtsblatt-mcp` (`publish.yml`, Stand
9fe4a6d), die #102 behoben hat. Sie läuft unter gawk und mawk.

**Die Testvorlage aus Modus 5 ist die Fassung aus dem Piloten.** Sie liest
zusätzlich `.claude/hooks/*.sh`, und die Imports stehen einzeln: Die alte
Fassung war bei den Breiten 88, 100, 110 und 120 bereits formatgerecht,
scheiterte aber an `ruff check` mit dem Regelsatz, den das Portfolio meist
wählt (`E401`, `I001`). Die Schleife desselben Modus liest jetzt dieselben vier
Quellen wie die Vorlage.

**`PYTHONIOENCODING` wirkt nur bei umgeleiteter Ausgabe.** An der interaktiven
Windows-Konsole übergeht Python die Variable, gemessen mit Python 3.13.18. Ein
Lauf von Hand im Fenster misst deshalb auch mit gesetzter Variable nicht
cp1252.

**`amtsblatt-mcp` ist nicht mehr offen**, `check_version_sync.py` ist mit #103
behoben.

`tests/test_ops_005_catalog_code.py` fährt die Suche aus Modus 1 gegen ein
Fixture mit jedem dieser Fälle, prüft die Vorlage bei allen vier Breiten und
hält die Quellen von Schleife und Vorlage zusammen. Ein neuer Fall in
`tests/test_ops_005_mode5_loop.py` verlangt, dass ein nur im Hook erwähntes
Skript als `UNGEPRUEFT` erscheint. Gegen den alten Katalog sind fünf dieser
Tests rot. Re-Audit: feuert nicht, siehe
[`docs/re-audit-queue.md`](docs/re-audit-queue.md).

### Geändert — `OPS-005`, dritte Ausprägung der fremden Laufzeit und ein Kriterium für den Bericht

**`python3` unter Windows.** Ein Hook oder eine Anleitung mit `python3
scripts/…` läuft dort in einem fremden Python: Eine venv legt nur `python.exe`
an, und `python3` landet auch bei aktivierter venv beim App-Alias aus dem
Store. Gemessen auf Windows 11 mit einer venv auf Python 3.13.18 vorn im
`PATH`, in Git Bash und PowerShell: `python3` startet Python 3.11.9 aus
`WindowsApps`. Im Portfolio steht `python3` an sechs Stellen in vier Repos,
fünfmal als pre-commit-`entry`. Dazu eine Suche in Modus 5, ein Pass-Kriterium
und eine Zeile unter Common Failures.

**Der Pfadtrenner-Fall ist ausgeführt.** `check_version_sync.py:129` aus
`amtsblatt-mcp` in einer Wegwerf-Kopie: Unter Windows meldet es
`src\amtsblatt_mcp\_version.py:1`, mit `.as_posix()` `src/amtsblatt_mcp/_version.py:1`.
Der Klon blieb unverändert.

**Ungeprüft steht beim Namen im Bericht.** Modus 5 und die Pass Criteria
verlangen ausdrücklich, dass jedes erwähnte, aber nicht gefahrene Skript
(`UNGEPRUEFT`, `NICHT_GEFAHREN`) im Audit-Bericht mit Pfad und Grund als
ungeprüft erscheint. Eine Zahl ohne Namen genügt nicht. Re-Audit: feuert nicht
(`advisory`).

### Geändert — `IDENT-003`, drei Beispiele, die nicht taten, was der Text sagt

**Modus 2 findet den Versions-Sync.** Das Muster kannte `jq '.`, also ein
`jq`, dem der Filter direkt folgt. Das Portfolio setzt seine Version aber mit
`jq --arg v "$VERSION" '…'`, und das blieb in 41 Repos unsichtbar, darunter
`publish.yml` in `amtsblatt-mcp` (Stand 9fe4a6d, Zeile 93). Mit `jq .*--arg`
sind es im Portfolio-Checkout vom 22.11. 103 Treffer statt 62.

**Modus 3 fährt die Form, die jeden Eintrag setzt.** Das Beispiel stand auf
`.packages[0].version`, also genau auf dem Fehler, den der Absatz darunter
beschreibt. Jetzt hängt es einen zweiten Package-Eintrag an und setzt
`.packages[].version`; mit `.packages[0]` an derselben Stelle behält die
letzte Zeile die alte Version. Gefahren mit jq 1.8.2 gegen `server.json` aus
`amtsblatt-mcp`.

**Modus 1 ohne Heredoc.** Der `python - <<'EOF'`-Block verstiess gegen
`SKILL.md` 0.3. An seiner Stelle steht `scripts/check_version_sync.py`, das
42 von 45 Repos mitbringen, und für Repos ohne das Skript drei `grep`-Zeilen.

`tests/test_ident_003_catalog_code.py` zieht den Block aus Modus 3 aus der
Check-Datei und fährt ihn samt Gegenprobe; ohne `jq` überspringt er. Gegen
den alten Katalog sind beide Tests rot. Re-Audit: feuert nicht (`medium`).

### Geändert — `OPS-006`, der Windows-Pfad und die Grenzen des Rats

Das Pass-Kriterium zum Installationsrat nennt neben `.venv/bin/python` auch
`.venv\Scripts\python.exe`. Neben dem empfohlenen Rat steht jetzt, was er
voraussetzt: `uv pip install --python .venv` braucht `uv` und gilt nur im
Wurzelverzeichnis des Repos. Gemessen endet er aus `scripts/` heraus mit Exit 2
und `No virtual environment found for executable name .venv`, laut und ohne
daneben zu installieren. Der Weg über `python -m pip` braucht pip in der venv,
und `uv venv` legt keins an (`No module named pip`). Re-Audit: feuert nicht
(`advisory`, das Kriterium wird genauer, nicht strenger).

### Behoben — die eigenen Werkzeuge halten `OPS-006` ein

Sechs Stellen rieten zu einem `pip install` ohne Zielumgebung: bei fehlendem
PyYAML `tools/eval_applicability.py`, `tools/validate_profile.py` und
`tools/verify_inventory.py`, in der Harness `tools/gates/references.py`
(`-r requirements-reference.txt`) und `tools/gates/toolchain.py`
(`ruff==<Pin>`), dazu `audit-portfolio.sh` (`pip install yq`). Die Python-Stellen
nutzen jetzt `install_hint()` aus `tools/path_utils.py`: Der Rat nennt das
Python, das gerade läuft, einmal als `uv pip install --python <exe>` und einmal
als `<exe> -m pip install` für Umgebungen mit pip. `audit-portfolio.sh` rät zu
`uv tool install yq`, einer eigenen Werkzeug-Umgebung.

`tests/test_install_hints.py` liest jede Zeichenkette, die ein Werkzeug unter
`tools/`, `skills/` und in der Wurzel ausgeben kann, und die `echo`-Zeilen der
Shell-Skripte. Zwei Stellen, die nur beschreiben, wie die Workflows
installieren, stehen mit Grund auf einer Ausnahmeliste. Gegen den alten Stand
nennt der Test genau die sechs Stellen.

### Behoben — `tools/sweeps/fid006_sweep.py` bricht unter cp1252 nicht mehr an eigenen Funden ab

Der Sweep schrieb sein JSON mit `ensure_ascii=False`. Ein Feldname aus dem
geprüften Quelltext mit einem Zeichen ausserhalb von cp1252 beendete den Lauf
unter Windows mit umgeleiteter Ausgabe mit `UnicodeEncodeError`, am Fund und
nicht an einem Fehler. Jetzt stehen solche Zeichen als `\u`-Escape im JSON, das
dieselben Daten liefert. `tests/test_fid006_sweep.py` fährt den Sweep unter
`PYTHONIOENCODING=cp1252` gegen einen Fund mit dem Pfeil U+2192; gegen die alte
Fassung ist er rot.

### Geändert — README: `PYTHONUTF8=1` nur noch pro Sitzung

Beide READMEs empfahlen, `PYTHONUTF8=1` dauerhaft im Benutzerprofil zu setzen.
Die Einstellung erreicht dann jeden pre-commit-Hook und jedes Gate auf dem
Gerät und verdeckt den cp1252-Abbruch, den `OPS-005` Modus 5 sucht: Gemessen
endet ein Gate mit U+2192 in der Erfolgsmeldung bei umgeleiteter Ausgabe mit
der Einstellung mit Exit 0, ohne sie mit `UnicodeEncodeError` und Exit 1. Jetzt
steht dort, passend zu `SKILL.md` 0.1, das Setzen für die Audit-Sitzung, der
Grund, und wie man eine früher dauerhaft gesetzte Variable wieder entfernt.

### Entfernt — `scripts/build-skill.sh`

Ein Builder, ein Weg: `python tools/build_skill.py`. Die Shell-Hülle setzte nur
`PYTHONUTF8=1`, und das leistet `force_utf8_stdio()` in `build_skill.py`
selbst; gemessen baut es unter `PYTHONIOENCODING=cp1252` mit umgeleiteter
Ausgabe mit Exit 0 ein byte-gleiches Archiv. Nachgezogen sind die Meldung im
Release-Workflow, je zwei Stellen in beiden READMEs, der Rat in Check 5
(`tools/suites/mcp_audit/skill_archive.py`) samt seinem Test und der Docstring
von `tools/build_skill.py`. `scripts/validate.sh` bleibt. Frühere Einträge in
diesem CHANGELOG nennen das Skript weiter, weil es damals so hiess.

## [v3.3.0] — 2026-11-24 — Erwähnt heisst nicht ausführbar

Der Katalog bleibt bei 120 Checks. Neu ist ein Werkzeug, der cp1252-Sweep.
Die Bash-Schleife aus `OPS-005` Modus 5 führte seit v3.2.0 im geprüften Repo
jedes Skript aus, das ein Workflow oder pre-commit erwähnt. Jetzt fährt sie nur noch
eingetragene Gates, und die Testvorlage desselben Modus ist einsetzbar. §5
löst kein Re-Audit aus, siehe [`docs/re-audit-queue.md`](docs/re-audit-queue.md).

### Neu — `tools/sweeps/cp1252_sweep.py`, Leseliste zu `OPS-005` Modus 5

`OPS-005` beschreibt seit v3.2.0, dass Gates mit Zeichen ausserhalb von cp1252
in der Ausgabe unter Windows abbrechen, sobald stdout umgeleitet ist. Welche
Repos betroffen sind, war nicht erhoben. Der Sweep erhebt es über ein
Verzeichnis mit einem Klon je Repo. Er klassiert jede Zeichenkette unter
`scripts/` über den Syntaxbaum als Docstring, als Eingabedatum (Argument einer
Regex-Funktion) oder als Kandidat und markiert, welche Skripte ein Workflow
oder pre-commit aufruft. Ein Pfeil im Kommentar ist kein Fund, eine
Escape-Folge im Quelltext ist einer.

Mit `--lauf` fährt er `check_version_sync.py` und `check_ruff_pin.py` unter
`PYTHONIOENCODING=cp1252`. Das kann einen Fund bestätigen, aber nicht
entlasten, und so steht es im Docstring und im Ergebnis. Mitgezählt werden
ruff-Pins, Zeilenbreite, der Rat aus `OPS-006`, `.gitignore` und `CLAUDE.md`.

Vom Auftrag weicht eine Einordnung ab: Der Ersatztext von `re.sub` und
`re.subn` gilt als Kandidat, obwohl er Argument einer Regex-Funktion ist. Er
wird geschrieben und nicht gelesen. Im Portfolio kommt der Fall nicht vor.

Die eigene Ausgabe ist reines ASCII, und `tests/test_cp1252_sweep.py` fährt
den Sweep in jedem Test gegen einen strikten cp1252-Strom.

### Geändert — `OPS-005`, die Testvorlage aus Modus 5 ist einsetzbar

Ihr zweiter Test verlangte, dass jedes in Workflows erwähnte Skript in `GATES`
steht. Skripte, die Argumente oder das Netz brauchen, gehören dort aber nicht
hin. An Kopien aller 45 Repos gefahren war er 45-mal rot. Neu gibt es
`NICHT_GEFAHREN`, eine Ausnahmeliste mit Pflicht zum Grund. Ein neues Skript,
eine veraltete Ausnahme, ein leerer Grund und ein doppelt geführtes Skript
machen den Test rot. Die Ausnahme entlastet nicht, sie macht sichtbar, was
ungeprüft ist.

Der erste Test war für ein Gate, das es nicht gibt, grün: Beide Läufe enden mit
Exit 2 und ohne Traceback. Er prüft jetzt zuerst, ob die Datei da ist. Das
Pass-Kriterium nennt die Ausnahme. §5 feuert nicht (`advisory`).

### Behoben — `OPS-005`, die Bash-Schleife aus Modus 5 verändert das geprüfte Repo nicht mehr

Sie führte jedes Skript aus, das ein Workflow oder pre-commit erwähnt, auch in
einem Kommentar. In vier Repos gehört `record_fixtures.py` dazu, das ins Netz
geht und Fixtures überschreibt. Dazu legte sie `err.txt` und `__pycache__` ins
geprüfte Repo, und ein Gate, das es nicht gibt, galt als bestanden.

Neu fährt sie nur Gates, die jemand nach dem Lesen einträgt. Der Rest erscheint
als `UNGEPRUEFT`, eine fehlende Datei als `FEHLT`, und die Fehlerausgabe liegt
ausserhalb des Repos. `tests/test_ops_005_mode5_loop.py` zieht den Block aus der
Check-Datei und fährt ihn gegen ein Wegwerf-Repo. An Kopien aller 45 Repos
meldet sie dieselben 40 Befunde wie der Sweep und ändert keine Datei. §5 feuert
nicht (`advisory`).

### Dokumentation — Re-Audit-Warteschlange: `v3.1.0` nachgetragen, Herkunft geklärt

`v3.1.0` hatte in [`docs/re-audit-queue.md`](docs/re-audit-queue.md) keinen
Abschnitt. Nachgetragen ist, dass nichts gefeuert hat: `checks/` ist in `v3.0.0`
und `v3.1.0` derselbe Git-Baum. Die Serverseite von §5e ist für das Fenster
nicht erhoben und steht so da.

`check_release_artifacts.py` und `validate_repo.py` stammen aus dem Skill
`github-repo`. Das war vermutet und ist jetzt verglichen. Die offenen Entscheide
zum Rollout tragen je einen Vorschlag.

### Dokumentation — Re-Audit-Warteschlange: der cp1252-Sweep über 45 Repos

[`docs/re-audit-queue.md`](docs/re-audit-queue.md) führt das Ergebnis, jeden
Kandidaten nach dem Nachlesen eingestuft. 43 Repos haben Kandidaten, in 42
bricht mindestens ein Gate, 40 davon bestätigt der Lauf. Von 236 Kandidaten
bestätigt das Nachlesen 163, stuft 20 zurück und verwirft 53. `OPS-006` trifft
41 von 41 Repos mit `check_ruff_pin.py`. §5 feuert nicht.

Dazu ein Rollout-Plan ohne Ausführung. Ein Trockenlauf an Kopien belegt den
Ersatz: 40-mal Exit 1 vorher, 40-mal Exit 0 nachher, ohne Befund von ruff. Er
hat auch den Mangel der Vorlage in `OPS-005` gezeigt, der oben behoben ist.

Der Abschnitt vom 21.11. heisst jetzt `v3.2.0` statt `[Unreleased]`, und die
Kopfzeile nennt `v3.2.0` als letztes geprüftes Release.

## [v3.2.0] — 2026-11-21 — Grün unter der eigenen Laufzeit ist nicht grün

Der Katalog bleibt bei 120 Checks. Drei Checks werden schärfer, und SKILL.md
an zwei Stellen genauer. §5 löst kein Re-Audit aus, siehe
[`docs/re-audit-queue.md`](docs/re-audit-queue.md).

### Geändert — `OPS-005`, siebte Ausprägung: der Check lief nur unter der eigenen Laufzeit

Gate-Skripte, die in ihrer Ausgabe einen Pfeil U+2192 drucken, enden unter
Windows mit Exit 1, obwohl die Prüfung bestanden hat. Das passiert, sobald die
Ausgabe umgeleitet ist (Pipe, pre-commit, Agent). Dann schreibt Python stdout
in cp1252, und das Zeichen löst einen `UnicodeEncodeError` aus. Im
interaktiven Fenster fällt es nicht auf, und die Linux-CI ist grün. Gemessen
in `swiss-snb-mcp` (#87), `swiss-cultural-heritage-mcp` (#111) und
`amtsblatt-mcp` (`scripts/check_version_sync.py`, offen). Die zweite
Ausprägung ist der Pfadtrenner: `relative_to()` druckt unter Windows `\`, der
Test erwartet `/`. Die Gegenrichtung belegt `github-repo-skill` #33: Das
Archiv war lokal 71'570 Bytes und auf dem Runner 71'299 Bytes gross, bei
identischem Inhalt.

Neu sind Modus 5 (`runtime_test`, jedes Gate einmal unter
`PYTHONIOENCODING=cp1252`, verlangt sind kein Traceback und derselbe
Exit-Code wie ohne), ein Pass-Kriterium, eine Common-Failure-Zeile,
Remediation-Schritt 8 und ein Pass-Pattern als Verhaltenstest ohne
Meldungstexte. Abgegrenzt ist zweierlei: Ein Zeichen, das Eingabedatum ist
(Regex gegen Logs), ist kein Befund, und «im interaktiven Fenster grün» ist
kein Pass. Das Pass-Pattern ist einmal real gelaufen, gegen eine Kopie von
`amtsblatt-mcp`: mit dem Pfeil rot, mit `->` grün.

### Geändert — `IDENT-003`: `->` statt Pfeil in Vorlage und Pass-Kriterium

Die Remediation-Vorlage war die Quelle des Zeichens: Sie hat den Fehler über
die Repos ausgerollt, die sie übernahmen. Vorlage und Pass-Kriterium
schreiben jetzt `->`, und ein Satz begründet es: Gate-Ausgaben müssen in
cp1252 kodierbar sein.

### Geändert — `OPS-006`, fünfte Ausprägung: der Rat eines Gates nennt die Umgebung

`check_ruff_pin.py` riet «Angleichen mit: `pip install -e ".[dev]"`». Ohne
aktive Umgebung landet das im System-Python und überschreibt dort das ruff,
gegen das andere Repos prüfen. Am 20.11.2026 wurde so aus 0.16.9 unbemerkt
0.17.3. Neu sind die Ausprägung, ein Pass-Kriterium, eine Common-Failure-Zeile
und Remediation-Schritt 6.

### Geändert — SKILL.md 0.1: UTF-8 gilt für die Werkzeuge des Skills, nicht für die Gates des Ziels

Ein Audit von `amtsblatt-mcp` gegen `OPS-005` hat den Fehler aus der siebten
Ausprägung nicht gefunden, aus zwei Gründen. 0.1 schrieb UTF-8 für jeden
Python-Aufruf vor, also liefen auch die Gates des Ziel-Repos im UTF-8-Modus
durch. Und als eines trotzdem abstürzte, wurde das als «UnicodeEncodeError
unter cp1252, kein Befund über das Repo» eingeordnet und mit `-X utf8`
wiederholt. 0.1 grenzt jetzt ab: Die Vorgabe gilt für die Werkzeuge des
Skills. Bricht ein Gate des Ziels an seiner eigenen Ausgabe ab, ist das ein
Befund über das Repo und kein Messartefakt.

### Behoben — SKILL.md, Katalog-Versionierung 3b nennt den Builder, der überall läuft

3b nannte `bash scripts/build-skill.sh`, den bash-Wrapper, statt des Builders
selbst. Den Builder ruft auch `release.yml` direkt auf, und er läuft ohne
bash. 3b nennt jetzt `python tools/build_skill.py`. Der Wrapper bleibt
bestehen, die READMEs nennen beide Wege.

## [v3.1.0] — 2026-10-04 — Was nicht abgefragt wird, widerspricht auch nicht

Der Katalog ist **unverändert**: 120 Checks in zwölf Kategorien auf zwei
Spec-Baselines. Keine Severity, keine Reichweite, kein Kriterium, keine
Adoptionsstufe bewegt sich — kein Verdikt kippt, und §5 löst kein Re-Audit aus.

Was sich bewegt hat, ist das, was dieses Repo über sich selbst und über das
Portfolio **weiss**. Dreizehn der vierzehn Einträge unten haben dieselbe Form,
und der Satz dafür steht im `seco-labor-mcp`-Absatz: *ein Feld, das man nicht
abfragt, widerspricht auch nicht.*

- Die Erhebung fragte den Tracker nach drei Feldern; `Notizen` war nicht
  darunter und trug den Beleg.
- Ein Lauf suchte Audit-Verzeichnisse nur unter `audits/` und meldete zwölf
  Server als «nie auditiert» — es gibt drei Verzeichnisnamen und drei Layouts.
- Ein Parser schnitt `dependencies` an einem `]` am Zeilenanfang und
  verschluckte `lindas-mcp` still, weil dessen Liste auf einer Zeile steht.
- Der ruff-Pin stand dreimal im Repo, geprüft waren zwei; die Kopie in
  `test.yml` lief ungeprüft mit.
- `MCP-Spec-Version` hatte einen Default, den SKILL.md §1.1 ausschliesst — mit
  Warnung, aber **nach** dem Schreiben der Datei.
- §5e stand mit «zwei Servern» da; gemessen sind es **39 von 42**.

Keiner dieser Fälle war still im Sinne von «unbemerkt wegen eines Defekts».
Jeder war still, weil an der Stelle niemand nachgefragt hat — und eine Lücke,
die niemand abfragt, meldet sich nicht von selbst. Das ist dieselbe
Fehlerklasse, gegen die im Katalog `FID`, `DRIFT` und `OPS-004` stehen,
angewandt auf den Katalog selbst.

### Geändert — der ruff-Pin hat eine Quelle: `requirements-lint.txt`

Die Version stand dreimal im Repo: in `lint.yml`, in `test.yml` und in der
`rev` des Pre-Commit-Hooks. Geprüft wurden davon zwei — Check 1 hielt `lint.yml`
gegen den Hook. **Die Kopie in `test.yml` lief ungeprüft mit**; hätte jemand
nur sie angehoben oder vergessen, hätte `transport/6` in der Test-Matrix mit
einer anderen ruff gemessen als der lint-Job, und nichts hätte es gesagt.

Neu steht die Zahl nur noch in `requirements-lint.txt`. Beide Workflows
installieren mit `pip install -r requirements-lint.txt`; die `rev` bleibt, weil
pre-commit eine eigene Umgebung baut und die Datei nicht lesen kann, und wird
gegen die Quelle gehalten. Dieselbe Umstellung wie in `mcp-continuous-auditor`
(#104) und die Regel aus `github-repo-skill` §8.1: die Kopien entfernen, statt
sie zu bewachen.

- **`tools/gates/toolchain.py`**: `compare()` nimmt Quelle, Hook und die
  Workflow-Texte. Zwei neue Befunde, beide unabhängig vom Wert: `ZWEITE QUELLE`,
  wenn ein Workflow selbst pinnt — auch mit der richtigen Zahl —, und
  `NICHT VERDRAHTET`, wenn er nicht aus der Datei installiert. Jeder Befund wird
  genannt, nicht nur der erste. Die Gates nehmen `pin_source` und `workflows`
  statt `ci_workflow`.
- **Check 1 und 2** (`mcp_audit`-Suite) lesen `requirements-lint.txt` und halten
  `lint.yml` **und** `test.yml`.
- **`tools/check_ruff_pin.py` / `check_ruff_version.py`**: Einstiege für Hook
  und CLI auf dieselbe Quelle umgestellt.
- **Vier READMEs der integrierten Skills** wiesen noch
  `pip install ruff==0.16.1` an — eine veraltete Zahl in der Dokumentation, zwei
  Versionen hinter dem Pin. Sie verweisen jetzt auf `-r requirements-lint.txt`.

Die Version bleibt `0.16.3`. Sie anzuheben ist eine eigene, gemessene
Entscheidung.

### Behoben — der `seco-labor-mcp`-Absatz war schärfer als die Lage

Der Abschnitt vom 2026-08-19 schrieb, drei Stellen behaupteten ein Audit und die
Evidenz dazu sei ein Satz, der sagt, dass Evidenz hinzugefügt werden *könnte* —
mit dem Schluss, fällig sei ein **Erst**-Audit.

Der Beleg dagegen lag im Tracker, in einem Feld, das die Erhebung nicht
abgefragt hatte. `Notizen` führt den Lauf aus: «Audit-Zyklus mit
mcp-audit-skill abgeschlossen (2026-05-26). 13 Findings adressiert: 2 HIGH …
4 MEDIUM … Geliefert über 6 PRs … Tests 34 → 69, alle CI-Runs grün, 0 Reverts.
Release v0.3.0 auf PyPI.» Datum, Findings nach Severity, PR-Nummern,
Testzahlen. `Abgeschlossen` mit 0 offenen Findings ist damit belegt und nicht
behauptet.

Die Lücke ist eine andere: Der Report wurde nie ins Repo gestellt, während
`portfolio.json` den Server als `audit: published` führt und im selben Dokument
`published_evidence_recommended: true` setzt. Ein Veröffentlichungsdefizit, kein
fehlendes Audit — und nicht durch eine Statusänderung zu beheben.

**Warum der Fehler möglich war**, und deshalb steht es in der «Herkunft der
Zahlen»: Die Erhebung fragte den Tracker nur nach den Feldern, die in die
Sortierung eingehen — `Auth-Modell`, `Findings`, `Produktiv genutzt`. `Notizen`
war nicht in der Abfrage, und ein Feld, das man nicht abfragt, widerspricht auch
nicht. Dieselbe Form wie die Verzeichnisfalle im selben Abschnitt: Die Erhebung
fand nichts, weil sie an der Stelle nicht gesucht hat.

Der alte Wortlaut ist im Absatz benannt, statt ersetzt zu werden — aus demselben
Grund wie bei der «2 Server»-Zahl in `v3.0.0`.


### Hinzugefügt — die §5e-Warteschlange hat jetzt eine Reihenfolge

Der Nachtrag vom 2026-08-17 stellte fest, **dass** 39 Server unter §5e stehen,
und sagte nichts darüber, in welcher Reihenfolge. Wie bei `v2.0.0` entscheidet
damit nicht das *Ob*, sondern das *Wann* — §5 Punkt 4 verlangt ausdrücklich kein
automatisches Reaudit.

Fünf Stufen, sortiert nach gestapelten Auslösern: **4** Server tragen zusätzlich
`SEC-003` (`Auth-Modell: API-Key`), **5** sind extern genutzt, **2** standen
schon in `v2.0.0` unter «überholter Katalogstand», **28** tragen §5e allein,
**3** fallen nicht darunter (`fastmcp` 3.x → `mcp<2.0`). Innerhalb einer Stufe
nach offenen Findings, dann nach Audit-Alter.

Bewusst nicht in der Sortierung: die Severity (bei allen 39 dieselbe, weil
derselbe Auslöser greift) und der `Prio`-Wert aus dem Tracker (mischt Reife und
Risiko für die *Erst*-Triage und beantwortet eine andere Frage).

### Behoben — zwei Aussagen dieser Datei hielten der Messung nicht stand

**`i14y-mcp` ist auditiert, zweimal.** Der `v2.0.0`-Abschnitt schliesst ihn mit
«Noch nie auditiert — es gibt kein Ergebnis, das ungültig werden könnte» aus der
Warteschlange aus. Im Repo liegen zwei Läufe vom 2026-07-23 und 2026-07-24, der
zweite mit `production_ready: true` und 36 pass / 0 fail / 5 partial. Beide
datieren **vor** dem 2026-08-04 — der Satz war nicht veraltet, sondern schon beim
Schreiben falsch. Er stammte aus dem Tracker (`Triagiert`, Findings leer), und
der war nicht gegen das Repo gehalten. Er steht jetzt in Stufe 4.

**`seco-labor-mcp` hat gar keins.** Sein `audits/`-Verzeichnis enthält genau eine
Datei: eine README mit dem Satz, dass ein Audit abgeschlossen sei und Reports
hier abgelegt werden könnten. Tracker (`Abgeschlossen`, 0 Findings) und
`portfolio.json` (`audit: published`) behaupten dasselbe. Kein §5-Auslöser — es
gibt kein Ergebnis, das ungültig werden könnte —, sondern eine Lücke davor.

### Und die Gegenprobe, die den Abschnitt gerettet hat

Ein erster Lauf über die Audit-Verzeichnisse suchte nur `audits/`-Unterordner im
Run-ID-Format und meldete **zwölf** Server als «nie auditiert». Alle zwölf haben
Evidenz: Es gibt drei Verzeichnisnamen (`audits/` 40×, `docs/audit/` 2×,
`audit/` 1×) und drei Layouts (`<datum>-<name>/`, Run-IDs, flache `.md`).
Aufgefallen ist es, weil `portfolio.json` die Pfade selbst führt und die Zahl
dagegen nicht stimmte. Die Verzeichnisse kommen seither aus dem Index statt aus
einer Annahme.


### Behoben — `MCP-Spec-Version` hatte einen Default, den §1.1 ausschliesst

SKILL.md §1.1 sagt, das Feld «hat bewusst keinen Default». In
`audit-notion-sync.py` stand trotzdem `prop_select(…) or "2025-11-25"`.

**Der Fallback war nicht still** — das gehört zur Sache dazu. `pull` schrieb
danach eine Warnung auf stderr, nannte jede betroffene Zeile beim Namen und
erklärte in drei Zeilen, dass die geschriebene `portfolio.yaml` gegen die
falsche Katalog-Hälfte gemessen wird. `cmd_health` warnte zusätzlich, wenn die
Spalte im Schema fehlte, und `_defaulted` hielt den Rückfall pro Zeile fest.
Wer die Warnung las, wusste Bescheid.

Falsch war der **Zeitpunkt**: Die Datei war da schon geschrieben. Sie
validiert sauber, das Audit danach läuft, und in einem Batch-Pull über vierzig
Zeilen ist eine stderr-Zeile das, was man scrollt. §1.1 verlangt nicht eine
Warnung, sondern einen Stopp.

Jetzt gilt: leere Zelle → **kein Schlüssel** im Profil, und `cmd_pull` bricht
ab, **bevor** etwas geschrieben wird, mit denselben Namen in der Meldung. Ein
fehlender Schlüssel ist dabei nicht die bequemere Variante: `validate_profile`
meldet ihn als `missing`, und `baseline_applies()` gibt `baseline-unresolved`
statt `baseline-mismatch` zurück — «nicht gefragt» sieht nicht aus wie «passt
nicht», §2.6 eine Ebene höher.

`SDK-Sprache` bleibt bewusst eine Warnung: Der Default dort ist Python, und ein
falsch geratenes SDK fällt beim ersten SDK-Check auf, statt die geprüfte Menge
auszutauschen.

**Gegenprobe, beide Richtungen gefahren.** Abbruch entfernt → die zwei
Stopp-Zusagen fallen. Default wieder eingesetzt → die drei Zusagen über den
fehlenden Schlüssel fallen. Dazu `test_a_filled_column_still_writes`, damit ein
Abbruch, der *immer* feuert, nicht alles grün hält.

**Und eine Zahl korrigiert:** `cmd_health` sagte, ohne die Spalte liefen «die
vierzehn 2026-07-28-Checks» für niemanden. Es sind **elf** — die vier `beide`
laufen protokollunabhängig ohnehin.

### Hinzugefügt — §5e trägt 39 Server, nicht zwei

Nachtrag in `docs/re-audit-queue.md`. Der `v3.0.0`-Abschnitt zählte «Server,
die den neuen Stand sprechen: 2» — gezählt waren **Deklarationen**
(`MCP_PROTOCOL_VERSION` im Quelltext). Gemessen über alle 43 Repos fahren
**39 von 42** `mcp>=2.0.0,<3` und arbeiten damit auf `2026-07-28`; die drei
übrigen hängen über `fastmcp` 3.x an `mcp<2.0` und erreichen ihn nicht.

Der Tracker steht seit dem 2026-08-17 darauf. Damit trägt §5e mit seiner
Reichweite «pro Server, bei seiner Migration» 39 Server. Fünf `enforced`-Checks
fallen bei ihnen weg, elf `advisory` kommen dazu — **kein Verdikt kippt**, null
der elf sind `enforced`.

Die alte Zahl bleibt an ihrer Stelle stehen und wird im Nachtrag korrigiert.
Eine Zahl zurückzudatieren macht den Irrtum unsichtbar, und die Datei lebt
davon, dass man ihr ansieht, was wann bekannt war.

**Zweite Messfalle dokumentiert.** Ein Parser, der `dependencies` über
`^dependencies\s*=\s*\[(.*?)^\]` schnitt, verschluckte `lindas-mcp` still:
dessen Liste steht auf einer Zeile, es gibt kein `]` am Zeilenanfang. Aufgefallen
nur, weil zwei Läufe 36 und 37 sagten und die Differenz nachgesehen statt
gemittelt wurde.


### Hinzugefügt — §5e ist jetzt gemessen, und zwei Server stehen darunter

Der `v3.0.0`-Abschnitt der Warteschlange trug bis eben einen Absatz «nicht
gemessen»: ob seit dem 2026-08-08 ein Portfolio-Server seine
`mcp_spec_version` gewechselt hat. Er ist erhoben, über alle 43 Repos, und
liefert zwei getrennte Antworten.

**Für das Fenster: nein.** Jedes Repo bis vor den Stichtag vertieft und gegen
`HEAD` gehalten — keine Änderung an einer Protokoll- oder Spec-Version. Der
einzige Treffer ist ein README-Absatz in `swiss-cultural-heritage-mcp`, der
festhält, dass der Server die Aushandlung ausdrücklich **nicht** übersteuert.

**Ausserhalb des Fensters: zwei.** `amtsblatt-mcp` und
`swiss-procurement-mcp` pinnen `MCP_PROTOCOL_VERSION = "2026-07-28"`, beide
seit dem 2026-07-29 («migrate to mcp 2.x»). §5e hat mit der Reichweite «pro
Server, bei seiner Migration» damit gefeuert — und stand in dieser Datei
nirgends. Die beiden erscheinen bis heute nur unter «Nicht in der
Warteschlange · Audit läuft noch». Ihr letztes Audit lief einen Tag nach der
Migration, aber mit `skill_version: 1.0.0` gegen einen Katalog ohne
Baseline-Achse: fünf Checks haben bei ihnen einen Gegenstand gemessen, den ihr
Protokoll nicht mehr hat, elf wurden nie gestellt.

**Warum es nirgends auffiel:** Kein einziges Audit im Portfolio führt
`mcp_spec_version` — 85 Läufe in 31 von 43 Repos, keiner mit dem Feld. Der
jüngste Lauf überhaupt datiert auf den 2026-07-30, die höchste aufgezeichnete
`skill_version` ist 1.0.0, und Pflicht ist das Feld seit `v2.0.0`. Es gibt im
Portfolio kein Audit, gegen das §5e sich prüfen liesse.

**Die Falle in der Messung, ausgeschrieben:** Gesucht wurde nach Feld- und
Konstantennamen, nicht nach dem Wert. `2026-07-28` ist hier auch ein
gewöhnliches Datum — `swiss-environment-mcp` trägt
`LSV_VERIFIED_ON = "2026-07-28"` als Probendatum. Ein Scan über die
Zeichenkette hätte drei migrierte Server gemeldet statt zwei.

Nicht gemessen bleibt der Notion-Tracker: Der Code-Pin belegt, welches
Protokoll ein Server spricht, nicht was sein Profil behauptet. Nebenbefund
dazu — `portfolio.json` führt `current_mcp_spec_baseline: "2025-11-25"` als
**eine** Zahl fürs ganze Portfolio, `last_checked` einen Tag vor der
Migration, und seine 44 Server-Einträge tragen kein eigenes
`mcp_spec_version`, obwohl `required_report_metadata` es im selben Dokument
verlangt.

### Geändert — die Re-Audit-Warteschlange ist auf `v3.0.0` nachgezogen

`docs/re-audit-queue.md` stand auf **Stand 2026-08-08** und führte `v2.3.0` als
letztes geprüftes Release. Der `v3.0.0`-Eintrag weiter unten *behauptete*
bereits, die Warteschlange bleibe leer — geschrieben stand sie dort nicht. Nach
der Regel, die diese Datei selbst aufstellt, ist genau das der Ausfall: «Ein
Release, das in dieser Datei gar nicht auftaucht, ist von einem Release ohne
§5-Prüfung nicht zu unterscheiden.» Bei einem **Major** wiegt das schwerer statt
leichter, und eine Zusage im CHANGELOG ersetzt den Nachweis in der Warteschlange
nicht.

Der Abschnitt steht jetzt dort, mit jedem der fünf Auslöser a–e einzeln gemessen
statt zusammenfassend verneint: 120 Checks vor und nach dem Release, keine
Abweichung in `severity`, `applies_when`, `adoption` oder `spec_baseline`, und
die sieben geänderten Check-Dateien ändern neun Stellen — siebenmal unter
`## References`, einmal `## Description`, einmal `### Modus 3`, **keine** unter
`## Pass Criteria`. Zum leeren Ergebnis gehört die Gegenprobe, dass der Parser
die Felder überhaupt liest: 120× `severity`, 25× `adoption`, 20×
`spec_baseline`. Ohne sie wäre «keine Abweichung» von «kein Feld gelesen» nicht
zu unterscheiden.

**Und ein Befund, den der `v3.0.0`-Eintrag nicht nennt.** Der Katalog-Hash hat
sich trotzdem bewegt, `2bbded90…` → `d09a6031…`. `hash_catalog()` hasht die
Dateien und nicht die Kriterien, und die sieben Link-Umschreibungen der
Zusammenführung sind Dateien. Für §5 folgt daraus nichts, kein Verdikt fällt.
Für [§6.2](SKILL.md#62-vergleich-mit-dem-vorlauf-nur-innerhalb-einer-katalog-epoche)
folgt daraus alles: Jedes Audit gegen `v3.0.0` bekommt `comparable: false` gegen
jeden Vorlauf aus der `v2.3.0`-Epoche und druckt statt der Delta-Tabelle beide
Hashes und den Grund. Der Auditor zeigt gepinnt auf `tree/v3.0.0` — das gilt
also ab dem nächsten Lauf und nicht irgendwann. «Der Katalog ist unverändert»
und «der Katalog-Stand ist derselbe» sind zwei Aussagen, und nur die erste war
wahr.

Das eingecheckte `mcp-audit.skill` ist mitgezogen; `audit/5` hat es eingefordert.

### Behoben — der Baum nannte zwei Zahlen, die nichts hielt

Der Struktur-Abschnitt sagte «54 Dateien, 1713 Tests». Zwei Commits später
waren es 55 und 1720 — der Harness-Guard hatte selbst sieben Tests
mitgebracht. Die Zahl war also schon falsch, als sie gedruckt wurde.

**Nicht nachgezogen, sondern getrennt.** Eine Zahl, die sich mit jedem PR
ändert, gehört nicht in Prosa: Ein Gate darauf würde bei jeder fremden
Änderung rot und wäre nach zwei Wochen abgeschaltet. Die Testanzahl steht
deshalb gar nicht mehr im Baum; die Zeile nennt jetzt die Struktur, die stabil
ist.

Die **Mutationszahl** bleibt — sie ist eine Zusage und keine Beifang-Statistik
— und bekommt einen Guard in `tests/test_readme_harness_counts.py`, gegen die
drei Suiten-Registries. Genau diese Zahl war in dieser Sitzung schon **zweimal
von Hand zu korrigieren** (98 statt 101 im MERGE-PLAN, dann dieselbe Zahl im
Suite-Docstring). Beim dritten Mal ist es ein Test.

### Hinzugefügt — beide READMEs sagen jetzt, wie dieses Repository gebaut ist

Neuer Abschnitt **«How this repository is built» / «Wie dieses Repository gebaut
ist»** in `README.md` und `README.de.md`, zwischen den verwandten Repos und dem
Status: der Baum, die Harness mit ihren vier Suiten, woran die Prüfungen
gehalten werden, und was zwischen den beiden Repositories läuft.

Der Anlass ist, dass all das nirgends stand. Wer wissen wollte, wie die vier
Skills in einem Baum koexistieren, wozu `ABSORBED` und `RETIRED` da sind oder
warum der Auditor auf einen Tag statt auf `main` zeigt, fand es im Code oder im
MERGE-PLAN — also dort, wo niemand zuerst nachsieht.

**Und drei veraltete Stellen sind dabei ersetzt.** Beide READMEs schickten
Mitwirkende auf `bash scripts/validate.sh — die fünf nummerierten Gates`. Fünf
Gates gibt es seit der Zusammenführung nicht mehr; es sind 37 Prüfungen in vier
Suiten. Ebenso nannten `README.md`, `README.de.md` und `SKILL.md` «Check 5 in
`scripts/validate.sh`» statt `audit/5`.

### Behoben — «Check» hiess zwei Dinge, und ein Guard konnte sie nicht trennen

Beim Einbau schlug `test_prose_mentions_match_catalog` an: «README.md nennt 37
Checks, Katalog hat 120». Der Guard hatte recht — nach seinem Muster war das
eine Behauptung über den Katalog. Seit der Zusammenführung nennen die READMEs
aber zwei Sorten Zahl, und beide heissen «Check»: der **Katalog** hat 120, die
**Harness** fährt 37.

Der bequeme Ausweg wäre gewesen, den Guard Code-Blöcke überspringen zu lassen.
Das hätte eine echte Zusage abgeschaltet — eine falsche 120 in einem Code-Block
wäre danach durchgegangen. Stattdessen ist das Wort im Text **qualifiziert**
(«37 harness checks» / «37 Harness-Checks»), womit das Katalog-Muster dort gar
nicht mehr greift, und `tests/test_readme_harness_counts.py` legt die Zusage
daneben, die vorher fehlte:

- die Offline-Zahl gegen `all_checks(offline_only=True)`
- die Netz-Zahl gegen `all_checks()` — **37 und 38** sind beide richtig, je
  nachdem: `audit/13` hält das Git-Tag gegen den CHANGELOG und hat ohne Remote
  nichts zu lesen
- die Suiten-Tabelle **je Suite**, nicht nur als Summe. Eine Summe kann stimmen,
  während zwei Zeilen gegeneinander verschoben sind — dieselbe Fehlerklasse, für
  die `check_reported_numbers.py` je Status vergleicht
- ein Anker auf die Abschnittsüberschrift und einer auf jede README-Fassung

Unterm Strich wird mehr geprüft als vorher, nicht weniger. Gegen vier Mutationen
gehalten, alle rot — darunter der Fall, in dem die Summe stimmt und nur die
Verteilung falsch ist.

### Hinzugefügt — der Ketten-Wächter fragt jetzt in beide Richtungen

`tools/check_quality_chain.py` stellte bisher eine Frage: **Trägt jedes Repo aus
dem Manifest das Topic?** Das ist die Hälfte, die auffällt, wenn jemand ein Repo
hinzufügt und die Metadaten vergisst.

Die andere Hälfte fällt von selbst nie auf — ein Repo, das das Topic trägt und
**nicht** im Manifest steht. Genau das hat die Zusammenführung erzeugt: Ein
archiviertes Repository behält seine Topics. Die drei Herkunftsrepos standen
also weiter auf `github.com/topics/mcp-quality-chain`, während der Wächter grün
war und das Manifest stimmte. Wer die Kette über GitHub sucht — den einen Weg,
für den dieser Wächter überhaupt existiert —, fand fünf Einträge, von denen drei
Gräber waren.

`compare_carriers()` und `carrier_fix_commands()` sind dieselbe Bauart wie ihre
Gegenstücke: reine Funktionen, ohne Netz und ohne Dateizugriff, Netz nur in
`fetch_carriers()`. Drei Eigenarten der Such-API sind darin entschieden:

- **Ein leeres Ergebnis ist ein Befund.** Die deklarierten Repos tragen das
  Topic — das steht über die Repo-API fest. Findet die Suche daraufhin gar
  nichts, hat nicht der Bestand gestimmt, sondern der Index hat nicht
  geantwortet. `UNVERIFIED`, nicht «sauber».
- **Eine gekappte Trefferliste sagt es.** Mehr `total_count` als `items` heisst
  unvollständige Abdeckung; ein stummer Deckel liest sich hinterher wie
  Vollständigkeit.
- **Der Index hinkt nach.** Ein eben entferntes Topic kann noch eine Weile in
  der Suche stehen. Deshalb sucht diese Hälfte ausdrücklich **nicht** nach
  *fehlenden* Topics — dafür ist die Repo-API zuständig, die keinen Index
  dazwischen hat.

Für einen archivierten Träger druckt der Wächter das Paar
`unarchive … --remove-topic … archive`: Ein archiviertes Repository ist
schreibgeschützt, `--remove-topic` allein läuft dort ins Leere. Geschrieben wird
weiterhin nichts — Repo-Metadaten zu ändern gehört einem Menschen.

### Behoben — `quality-chain.yml` starb seit einer Woche vor seinem Bericht

Mit der Aufteilung in `members` (Skills) und `repos` (Metadaten-Träger) zog der
Wächter nach, der Workflow nicht: Seine Summary-Stufe las weiter `r["members"]`
und `m["stage"]`. Der Wächter lief korrekt und schrieb sein JSON; der Schritt
danach starb an `KeyError: 'members'`, bevor eine Zeile Bericht entstand. Der
Job war rot aus einem Grund, der mit der Kette nichts zu tun hatte, und der
eigentliche Befund erschien nirgends — Lauf `31452485540` vom 11.8.2026.

Das Reparieren allein hätte den Fehler nur verschoben. Das Python des Workflows
steckt in einem Heredoc, das ausser dem Runner niemand ausführt — also nichts,
wo `pytest` hinkommt, und genau die Sorte Code, die zwischen zwei Änderungen
auseinanderläuft, weil beide Seiten für sich stimmig aussehen.

`tests/test_quality_chain_workflow.py` holt das Skript aus dem YAML und führt es
gegen einen Bericht aus, den `main()` **wirklich** erzeugt hat — nicht gegen
einen von Hand nachgebauten, der bloss die eigene Annahme über das Schema
trüge. Der Heredoc-Marker ist dabei ein Anker: Verschwindet er, ist das ein
Fehler und kein stilles Durchwinken.

Geprüft gegen drei Mutationen: `members` statt `repos` (stirbt wie im echten
Lauf), die Bestands-Zeile aus der Tabelle entfernt, und der Anker umbenannt.
Alle drei werden rot.

## [v3.0.0] — 2026-08-11 — Fünf Repositories auf zwei

Der Katalog ist **unverändert**: 120 Checks in zwölf Kategorien auf zwei
Spec-Baselines, keine Severity, keine Reichweite, kein Kriterium, keine
Adoptionsstufe bewegt. **Die Re-Audit-Warteschlange bleibt deshalb leer** —
kein Auslöser aus [§5](SKILL.md#versionierung-des-check-katalogs) greift, und
kein bestehendes Audit-Verdikt ändert sich.

**Warum trotzdem ein Major.** Was sich bewegt hat, ist nicht der Katalog,
sondern das Repository um ihn herum. Es liefert jetzt **vier Skills** statt
einem; die Installationswege von dreien haben sich geändert, ihre Repos sind
archiviert, und `tools/checks/` heisst `tools/suites/`. Für jeden, der einem
der alten READMEs folgte oder ein Prüfmodul importierte, ist das ein Bruch.
SemVer misst die Schnittstelle, und die Schnittstelle dieses Repositories ist
nicht nur sein Katalog.

Was das im einzelnen war, steht in den Abschnitten darunter — sie sind aus
`[Unreleased]` übernommen und beschreiben die Phasen 0 bis 5 der
Zusammenführung. Der vollständige Nachweis, samt jeder Messung und jedem
offenen Punkt, liegt in
[`docs/consolidation/MERGE-PLAN.md`](docs/consolidation/MERGE-PLAN.md).

### Hinzugefügt — was sonst mit den Herkunftsrepos verschwunden wäre (Phase 5)

Ein archiviertes Repository fährt keine Workflows mehr. Alles, was nur dort
lief, hört damit auf — **ohne dass etwas rot wird**. Vor dem Archivieren stand
deshalb die Inventur, und sie hat zwei Lücken gefunden, beide in
`mcp-transport-hardening-skill`:

- **`transport/12` — die Vorlage importiert gegen die gepinnte SDK.** Dessen CI
  war die einzige Stelle, die `reference/patterns.py` gegen die *echte*
  SDK-Oberfläche hielt statt gegen ihren eigenen Text. Hier übersetzte
  `audit/10` sie nur, und `compileall` beweist weniger, als es klingt: Die
  Vorlage importiert `from mcp.server.mcpserver import MCPServer`, und die
  1.x-Fassung (`mcp.server.fastmcp`) gibt es in 2.0.0 nachweislich nicht mehr.
  Ein Import auf ein Modul, das es nicht mehr gibt, parst einwandfrei.
- **`.github/workflows/sdk-drift.yml`** — mitgezogen, liest den Pin jetzt aus
  `requirements-reference.txt` statt aus einer fremden `ci.yml`.

Die beiden sind eine Zusage in zwei Hälften: Der Pin (`mcp==2.0.0`) macht den
PR-Lauf reproduzierbar, der Wochenlauf macht die Drift sichtbar. Einzeln ist
jede eine halbe.

### Geändert — G9 hat einen zweiten Gegenstand

Die Import-Mechanik stand in `probe/3` und hatte genau einen Anlass («lädt die
Vorlage überhaupt?»). `transport/12` bringt einen zweiten, aus einem *anderen*
Grund («beschreibt sie noch die Oberfläche, die es gibt?»). Zwei Gründe, ein
Mechanismus — sie steht jetzt in `tools/gates/references.py::python_imports`.

### Behoben — die Auslagerung hat sofort etwas gekostet

Das Gate übernahm zunächst den `_`-Filter von `python_sources`, und **vier
Mutationen von `probe/3` wurden damit grün** — sie legen eine kaputte
`_mutant.py` ab. Die Mutationssuite hat es beim ersten Lauf gemeldet, einen Tag
nach ihrem Einzug; ohne sie wäre `probe/3` still schmaler geworden. Der Filter
ist jetzt ein Parameter, und warum die beiden Hälften verschieden zählen, steht
dort.

### Hinzugefügt — die Mutationssuiten (Phase 2b-iv-d)

`tests/suites/` führt **98** Mutationen über die drei Companion-Suiten — 45 für
`probe`, 36 für `fidelity`, 17 für `transport`. Zu jeder Prüfung gibt es
mindestens einen Baum, auf dem sie rot werden **muss**, samt der Zusicherung,
*was* sie dann sagt. Damit löst dieses Repository die letzte Zusage ein, die
seine READMEs schon gemacht hatten.

Von 192 Mutationen der Herkunftsrepos ziehen 98 mit. Der Rest gehörte zu den
repo-bezogenen Prüfungen: Wo `audit` denselben Gegenstand einmal statt viermal
prüft, braucht es auch nur eine Mutation. Der Wächter bleibt trotzdem scharf —
eine Prüfung ohne Mutation lässt die Suite fehlschlagen, ein Eintrag auf eine
Prüfung, die es nicht gibt, ebenfalls.

**Ein Format statt zwei.** Zwei Repos schrieben eine Dataclass mit *Prüfnummer*,
eines ein Tupel mit dem *Funktionsnamen*. Es gilt der Funktionsname: Die Nummern
sind seit Phase 0 suite-lokal — `audit/1` und `probe/1` gibt es beide —, eine
Mutation müsste also zusätzlich die Suite nennen.

### Behoben — drei stille Vorgaben in den Mutationen selbst

Alle drei sind beim ersten Lauf aufgefallen, und alle drei wären ohne die
`expect`-Zusicherung durchgegangen:

| Was | Wirkung |
|---|---|
| `regex_sub(count=1)` | «alle Regel-Überschriften umbenannt» benannte *eine* um — die Prüfung wurde rot, aber mit dem Befund für einen anderen Defekt |
| `replace(count=1)` | `retry_backoff.py` ruft `random.random()` **zweimal**; die Vorlage jitterte weiter, und die Mutation blieb **grün** |
| `fifteen` als «unbekanntes» Zahlwort | `ENGLISH_NUMBERS` reicht bis `twenty` — rot, aber im falschen Zweig |

Der zweite ist der teuerste: Eine Mutation, die grün bleibt, sieht aus wie eine
bestandene Prüfung.

### Entfernt — der synthetische Katalog-Generator, 230 Zeilen

`mcp-data-fidelity-skill` baute in seiner `conftest.py` einen Katalog nach, der
zu `SKILL.md` passt — samt einer eingestandenen Grenze: Er belegte, dass die
Prüfung einen *stimmigen* Katalog durchlässt, und ausdrücklich nicht, dass der
echte stimmt. Der echte liegt jetzt daneben, und
`test_der_unveraenderte_baum_ist_gruen` belegt genau das, was der Generator
nicht konnte.

**Kosten, gemessen:** Der Fixture-Baum ist eine Kopie des Arbeitsbaums (296
Dateien), einmal je Sitzung gebaut und je Test dupliziert. Die Suite geht von
5 s auf 25 s. Das ist der Preis dafür, dass die Prüfungen gegen den *echten*
Baum fahren statt gegen eine Attrappe, die die Anker per Konstruktion enthält.

### Geändert — die Companion-READMEs beschreiben jetzt diesen Baum (Phase 2b-iv-c)

Die sechs READMEs der drei eingezogenen Skills trugen seit Phase 3a ein
Status-Banner: «die unten genannten Pfade beschreiben noch das frühere
eigenständige Repository». Sie sind neu gefasst — Titel, Installation,
Projektstruktur, Ketten-Tabelle und der Companion-Abschnitt. Das Banner ist weg,
weil es nichts mehr zu warnen gibt.

Gemessen beim Umschreiben, alles seit Phase 3a falsch: `[LICENSE](LICENSE)` in
allen sechs (die Datei liegt in der Wurzel), `pip install -r
requirements-dev.txt` (nicht mitgezogen), und der Satz «jeder Check hat einen
Baum in `tests/mutations.py`» — die Mutationssuiten der drei Companions liegen
weiterhin in den Herkunftsrepos. Der letzte Punkt ist **nicht** behoben, sondern
benannt: Die READMEs sagen jetzt, dass das eine Absicht ist und keine Zusage.

Ausserdem seit sieben Regeln falsch: probes Companion-Abschnitt zählte **sechs**
Regeln von `mcp-data-fidelity` auf; es sind vierzehn. Die Liste ist nicht
nachgezogen, sondern **entfernt** worden — eine Kopie neben dem
Nachbarverzeichnis ist genau der Zustand, aus dem sie falsch wurde.

### Behoben — neun Ketten-Tabellen waren ungeprüft

`transport/4`, `fidelity/8` und `probe/10` hielten je die Ketten-Tabelle ihres
Skills; beim Einzug sind alle drei nach `audit/12` absorbiert worden. Das war
für die *Implementierung* richtig und für den *Gegenstand* falsch: `audit/12`
las die beiden READMEs der Wurzel und sonst nichts. Neun Tabellen blieben
zurück, und alle neun sagten weiter «Fünf Repos» statt «Vier Skills».

Drei davon stehen in den `SKILL.md` — den Dateien, die Claude tatsächlich lädt.
Sie blieben am längsten falsch, weil das Gate auf `###` bestand und sie `##`
führen. **Der Anker ist der Text der Überschrift, nicht ihre Tiefe.**

`audit/12` deckt jetzt **elf** Tabellen ab, und ein statischer Wächter hält
`CHAIN_SECTIONS` gegen den Baum: Eine vierte Companion-Datei fällt nicht wieder
still heraus.

### Geändert — `E501` und `W` sind im Lint

`ruff.toml` nahm die Zeilenlänge bis hierher ausdrücklich nicht in den
`select` — «das entscheidet der Formatter». Die Begründung ist beim Einzug von
`mcp-data-fidelity-skill` gefallen, dessen Prüfung 17 die Breite an *beiden*
Gates mass. Die 28 gemessenen Befunde (24× E501, 4× W605) sind **umbrochen,
nicht ausgenommen**; `audit/7` misst wieder beide Hälften.

Beim Messen widerlegt: Alle 24 E501-Zeilen hatte `ruff format` durchgelassen —
er bricht Prosa in Docstrings und Kommentaren nicht um. Die alte Begründung galt
für Code, nicht für Text.

### Entfernt — `companion/mcp-data-fidelity/`

Das Verzeichnis existierte nur, weil die beiden Skills einmal in einem Repo
lagen und dann nicht mehr. Sie liegen wieder in einem, als Geschwister unter
`skills/` — ein Zeiger auf den Ordner nebenan ist kein Zeiger, sondern ein
Umweg.

`probe/8` ist damit ohne Gegenstand, und das brauchte eine **zweite** Tabelle
neben `ABSORBED`: Die sagt «die Zusage steht jetzt in `audit/N`» und ist
nachprüfbar. Hier ist der Gegenstand weg — das ist ein anderer Grund, und
`RETIRED` nennt ihn getrennt. Der Registry-Test hält die Vereinigung aus allen
dreien gegen `1..N` und fällt zusätzlich, wenn eine Nummer in beiden Tabellen
steht.

### Hinzugefügt — die letzten beiden Companion-Suiten (Phase 2b-iv-b)

`tools/suites/mcp_data_source_probe/` führt **zehn** Prüfungen (1, 3, 5–9, 11,
17, 19), `tools/suites/mcp_data_fidelity/` **sechs** (2, 4–7, 14). Damit fahren
`scripts/validate.sh` und `python -m tools.harness` 37 Prüfungen über vier
Suiten in einem Kommando.

**Neun beziehungsweise zwölf der ursprünglichen Prüfungen sind nicht
mitgezogen** — ihr Gegenstand ist das *Repository* und nicht der Skill. Jede
Lücke steht mit ihrem neuen Ort in der `ABSORBED`-Tabelle ihrer Suite, und der
Registry-Test hält die Vereinigung aus registrierten und absorbierten Nummern
gegen `1..N`. Die Nummern aus den CHANGELOGs der Herkunftsrepos bleiben damit
gültig.

### Entfernt — der Katalog-Drift-Apparat, 640 Zeilen

`fidelity/14` hielt die Regel↔Check-Tabelle gegen den Katalog *dieses* Repos
und begründete ausführlich, warum sie nicht vor den Merge-Button gehört: «Das
ist keine Eigenschaft eines Commits, sondern der verstrichenen Zeit.» Das
stimmte, **solange Tabelle und Katalog in verschiedenen Repositories lagen**.
Seit Phase 3a liegen sie im selben Baum.

Die Prüfung ist deshalb ein gewöhnliches Offline-Gate geworden. Ersatzlos
entfallen: `scripts/linked_checks.py`, `weekly-drift.yml`, die drei
Umgebungsvariablen `$CATALOGUE_*` und die Unterscheidung «nicht erreichbar» vs.
«abgewichen». Der gepinnte Commit war die aufwendigste dieser Vorkehrungen —
zwei Abrufe von `main` könnten ein Release auseinanderliegen. Ein Arbeitsbaum
kann das nicht: er *ist* ein Stand.

### Behoben — ein Loch im portierten Code

`GERMAN_NUMBERS.get()` machte in der Katalog-Prüfung aus einem unbekannten
Zahlwort ein `None`, und der Vergleich darunter meldete daraufhin einen Drift:
«Tabelle sagt 'vier' (None), Katalog hat 4». Der Befund zeigte auf den
Katalog, während der Fehler in der Prüfdatei lag. Die Schwester-Prüfung in
probe hatte diesen Wächter schon.

Ebenfalls behoben: Der Wächter über die Importzeilen der Suiten lief nur gegen
`audit`. Mit der dritten Suite war das genau die Lücke, die er selbst
beschreibt — er ist jetzt über alle vier parametrisiert.

### Hinzugefügt — `requirements-reference.txt`

`probe/3` importiert die Vorlagen unter
`skills/mcp-data-source-probe/reference/` wirklich, statt sie nur zu
kompilieren, und braucht dafür `pydantic` und `httpx`. `lint.yml` installiert
sie. Fehlen sie, wird die Prüfung **rot** und nicht übersprungen.

### Geändert — die beiden offenen Fragen sind entschieden

- **Beide READMEs tragen ein Versions-Badge.** Es fehlte, weshalb G11 seit
  2b-iii-a ohne Gegenstand war. Es läuft jetzt als **`audit/16`** gegen die
  CHANGELOG-Spitze — damit ist G11 an allen Stellen gebunden, an denen es
  einen Gegenstand hat.
- **Die Schrittzahl in beiden READMEs steht auf acht** statt auf sechs.
  `SKILL.md` und der Slash-Command führen acht Schritte (0 bis 7); ob die
  READMEs veraltet waren oder «die Schritte 1 bis 6» meinten, stand nirgends
  im Repository. Jetzt ist es entschieden und steht unter Aufsicht.

Dafür hat das Zähl-Gate eine dritte Fähigkeit bekommen. Es kannte die
normative *Quelle* und *Spiegel*, die dieselbe Menge nummeriert aufzählen.
Eine Prosa-Aussage ist beides nicht: Sie zählt nicht auf, sie **behauptet**
eine Zahl. `claims` liest sie, und `as_number` nimmt Ziffer wie englisches
Zahlwort — der englische Text sagt «eight-step», der deutsche «8-Schritte».


### Hinzugefügt — die erste Companion-Suite (Phase 2b-iv-a)

`tools/suites/mcp_transport_hardening/` führt sechs Prüfungen für den
Transport-Skill: Frontmatter, Regel-Abschnitte, Regelzahl, Versions-Badge,
offene Namen und referenzierte Dateien. **G11 ist damit erstmals gebunden** —
das Gate stand seit 2b-iii-a ohne Gegenstand, weil die READMEs der Repo-Wurzel
kein Badge tragen.

**Fünf der ursprünglich elf Prüfungen sind nicht mitgezogen.** Ihr Gegenstand
ist das *Repository* und nicht der Skill: ruff-Pin, laufende ruff, getrackter
Bytecode, Ketten-Tabelle, GitHub-Description. Es gibt eine `ruff.toml`, einen
git-Index, ein Manifest — sie mitzunehmen hiesse, `ruff check` viermal über
denselben Baum zu fahren.

Damit hat die Suite Lücken in der Nummerierung, was mit der Zusage aus Phase 0
kollidiert. Aufgelöst über **`ABSORBED`**: Jede Suite nennt zu jeder Lücke,
wohin die Prüfung gegangen ist; geprüft wird die Vereinigung. Die Nummern
bleiben stehen, der Wächter bleibt scharf.

**Eine Änderung aus Phase 3a hatte eine Prüfung neutralisiert.** Die
`per-file-ignores` für `skills/*/reference/*.py` nehmen F821 aus — und genau
F821 sucht die Positivlisten-Prüfung. Sie fand null Namen und verweigerte
korrekt das Bestehen. Behoben, und beide Stellen sagen jetzt, dass sie
zusammengehören.


### Hinzugefügt — tote Workflow-Verweise werden gefangen (2b-iii-d)

- **`audit/15`** hält jeden Verweis auf eine Workflow-Datei gegen den Baum.
  Der Anlass steht im CHANGELOG eines Schwesterrepos: Eine Umbenennung liess
  drei Stellen namentlich auf die alte Datei zeigen; gefunden hat sie ein
  `grep` von Hand.

**Die einzige der sechzehn Familien, die erweitert und nicht bloss
zusammengelegt wurde.** Die Herkunftsfassung nahm an, jede `.yml`-Erwähnung
sei ein Verweis auf einen eigenen Workflow. Hier stimmt das nicht: Von sieben
unauflösbaren Erwähnungen waren vier Beispiele aus dem **Katalog**, die
beschreiben, was ein *geprüfter Server* haben soll.

`scope` nennt deshalb die Pfade, die über *dieses* Repository sprechen — als
Allowlist, weil in einem Monorepo mit Katalog der Regelfall die fremde Rede
ist. Ein Scope-Eintrag ohne Treffer ist selbst ein Befund.

Damit sind **16 von 16 generischen Prüffamilien** zusammengelegt.


### Hinzugefügt — `SKILL.md` und der Slash-Command führen denselben Ablauf (2b-iii-c)

- **`audit/14`** hält die acht nummerierten Schritte in `SKILL.md` gegen die
  `**Output Schritt N**`-Zeilen in `.claude/commands/audit-mcp.md`. Beide
  beschreiben denselben Ablauf an zwei Stellen; geprüft hat das bisher nichts.

Das generische Gate (`tools/gates/counts.py`) ist gegenüber allen drei
Herkunftsfassungen **schärfer**: Es prüft die Lückenlosigkeit und nicht nur die
Anzahl, und ein Spiegel muss dieselben *Nummern* nennen, nicht bloss gleich
viele. Wer Abschnitt 4 von sechs löscht, hat fünf — und eine reine
Anzahl-Prüfung wäre daneben grün geblieben.

**Offene Frage:** Beide READMEs sprechen vom «six-step workflow», während
`SKILL.md` acht Schritte führt. Ob das veraltet ist oder «die Schritte 1 bis 6»
meint — ohne Vorbereitung und bedingten Release-Vorschlag — steht nirgends im
Repository. `audit/14` rät das nicht; siehe `MERGE-PLAN.md`, 4.2h.


### Hinzugefügt — der Tag wird geprüft (Phase 2b-iii-b)

- **`audit/13`** — Tag und CHANGELOG-Spitze nennen dieselbe Version. Der Tag
  ist die dritte Stelle, die eine Version behauptet, und die einzige, die man
  nach dem Veröffentlichen nicht mehr stillschweigend korrigieren kann. Sie
  läuft mit `offline=False` im Tag-Lauf der CI; `scripts/validate.sh` zeigt
  deshalb weiterhin zwölf Prüfungen.

**Offener Befund, gemessen beim Zusammenführen von G13:** Die
GitHub-Description dieses Repos nennt **116 Checks**, der Katalog steht bei
**120**. Der Wächter dafür existiert (`tools/check_repo_description.py` plus
`repo-description.yml`) und greift korrekt — der Workflow ist auf `main` rot.
Reparieren kann das kein Commit: Die Description liegt ausserhalb des
Repositories und braucht ein `gh repo edit`.

`tools/gates/repo_meta.py` ist gebaut und getestet, aber noch nicht gebunden:
`check_repo_description.py` hat Tests, die seine Meldungstexte wörtlich
zusichern. Die zwei Einstiege auf eine Implementierung zu ziehen ändert diese
Texte und gehört in einen eigenen Schritt.


### Geändert — die Doku-Anker laufen über gemeinsame Gates (Phase 2b-iii-a)

Die Familien G10–G12 stehen jetzt in `tools/gates/skill_doc.py` und
`tools/gates/readmes.py`. Dazu zwei neue Gates für dieses Repo:

- **`audit/11`** — `SKILL.md` trägt ein wohlgeformtes Frontmatter. Der
  erwartete Name ist Parameter; die Erfolgsmeldung nennt den verbleibenden
  Spielraum der Description, weil die 1024-Zeichen-Grenze nah genug ist, dass
  eine ergänzte Trigger-Wendung sie in einer Bearbeitung reisst.
- **`audit/12`** — die Ketten-Tabelle nennt jedes Mitglied.

**`audit/12` ersetzt keine Prüfung, es vereinigt zwei.** Die Frage wurde hier
schon als pytest gestellt und in den drei Schwesterrepos als Check — mit je
einer eigenen, hart geführten Liste von fünf Repo-Namen. Seit Phase 3b sind es
vier Skills, die Kopien sagen also dasselbe Veraltete. Jetzt liest eine
Implementierung `docs/quality-chain.json`, und beide Einstiege rufen sie.

**G11 (Versions-Badge) ist gebaut, aber nicht verdrahtet:** Die READMEs
dieses Repos tragen kein Badge. Eines einzuführen wäre eine Änderung am
Produkt, nicht an der Zusammenführung. Sie ist gegen alle drei Companions
abgenommen und wird in 2b-iv gebunden.

Abgenommen gegen die vier Herkunftsbäume **und** die drei
`skills/<name>/`-Verzeichnisse: dreizehn Läufe, dreizehn grün.


### Hinzugefügt — drei weitere Prüfungen aus den Schwesterrepos (Phase 2b-ii)

Die Familien G7–G9 laufen jetzt über `tools/gates/hygiene.py` und
`tools/gates/references.py`. Dieses Repo bekommt dabei drei Gates dazu, die
es nicht hatte:

- **`audit/8`** — kein kompiliertes Python im Index. Belegte Vorgeschichte:
  In `mcp-data-source-probe-skill` war eine `.pyc` schon einmal eingecheckt
  (dessen CHANGELOG 1.1.0, «Removed»). Der Vorfall stand dokumentiert, ein
  Wächter dagegen fehlte — ein Schwesterrepo hatte ihn, zwei nicht.
- **`audit/9`** — jede referenzierte Datei ist da. Steht früh in der
  Nummerierung, weil sie die Abstürze der anderen erklärt.
- **`audit/10`** — die Vorlagen unter `skills/*/reference/` lassen sich
  übersetzen. Sie *importieren* zu wollen wäre falsch: Vorlagen-Code
  referenziert Namen, die erst im Zielserver existieren.

Das Muster von `audit/8` ist die **Vereinigung** der beiden Fassungen: probes
Regex und transports Tupel fanden je etwas, das dem anderen entging.

Abgenommen gegen alle vier echten Bäume mit je eigenen Parametern: zwölf
Läufe, zwölf grün.


### Hinzugefügt — zwei Prüfungen, die dieses Repo nicht hatte (Phase 2b-i)

Die Ruff-Familien G3–G6 laufen jetzt über eine Implementierung in
`tools/gates/ruff.py`. Aus der Zusammenführung fallen für dieses Repo zwei
neue Gates ab, die es bisher nur in den Schwesterrepos gab:

- **`audit/6`** legt eine absichtlich fehlerhafte Datei unter das
  Referenz-Verzeichnis und besteht darauf, dass beide Gates sie beim Namen
  nennen. Das ist fällig geworden: Phase 3a hat `ruff.toml` um
  `[lint.per-file-ignores]` für `skills/*/reference/*.py` erweitert — genau
  die Sorte Schalter, die ein Gate stillschweigend abschaltet, wenn ihn
  jemand weitet.
- **`audit/7`** misst, ob die deklarierte Zeilenbreite die ist, die auch
  durchgesetzt wird. Nicht dasselbe wie `tests/test_ruff_line_length.py`:
  Jener prüft, ob die Zahl die *richtige* ist, dieser, ob sie *wirkt*.

`audit/3` und `audit/4` haben dabei aus den anderen Fassungen dazugelernt:
`--no-cache` (sonst geht ein Ergebnis aus einem früheren Lauf als aktuelles
durch) und `--output-format=concise`.

**`lint_enforces_e501` hat bewusst keine Vorgabe.** Dieses Repo führt E501
ausdrücklich nicht im `select` — «das entscheidet der Formatter». Mit der
Fassung aus `mcp-data-fidelity-skill` wäre jeder Lauf hier rot geworden, aus
einem Grund, der in `ruff.toml` als Entscheidung dokumentiert steht. Anders
als bei `required_hooks` gibt es hier keine harmlose Seite, also muss jede
Suite es sagen.

Abgenommen gegen drei echte Bäume — audit, probe, fidelity — mit je eigenen
Parametern: zwölf Läufe, zwölf grün.


### Geändert — die Qualitätskette zählt Skills (Phase 3b)

Mitglied der Kette ist jetzt ein **Skill**, nicht ein Repo: vier statt fünf.
`mcp-continuous-auditor` ist keins — es ist die Laufzeit, die die Kette fährt,
und steht in beiden READMEs neben der Tabelle statt als fünfte Zeile darin.

- **`docs/quality-chain.json` führt zwei Listen.** `members` ist die Kette —
  vier Skills mit Stufe, Frage und `path`. `repos` sagt dem Wächter, wessen
  GitHub-Metadaten er prüft; das sind seit dem Einzug zwei. Beides in einer
  Liste ginge nur, solange Skill und Repo dasselbe waren.
- **`path` je Mitglied ist neu und wird geprüft:** Jedes Mitglied zeigt auf
  eine echte `SKILL.md`, deren Frontmatter-`name` mit dem Manifest
  übereinstimmt. Das Manifest steht damit gegen den Baum statt gegen eine
  Annahme.
- **`tools/check_quality_chain.py` iteriert `repos` statt `members`.** Topic
  und Homepage sind Eigenschaften eines Repositories — drei der vier Skills
  haben seit Phase 3a keins mehr.
- **Beide READMEs** nennen vier Skills mit Link ins jeweilige
  `skills/`-Verzeichnis; der Auditor steht darunter in der Prosa.

Betroffen: `docs/quality-chain.json`, `tools/check_quality_chain.py`,
`tests/test_quality_chain.py`, `README.md`, `README.de.md`,
`mcp-audit.skill`. Kein Check geändert, kein Verdikt gekippt — der Katalog
steht unverändert bei 120.


### Hinzugefügt — die drei Companion-Skills ziehen ein (Phase 3a)

`mcp-data-source-probe`, `mcp-data-fidelity` und `mcp-transport-hardening`
liegen jetzt unter `skills/<name>/`, eingezogen per `git subtree`. Die
Historie der Herkunftsrepos ist erhalten:
`git log --follow skills/<name>/SKILL.md` liest sie.

Mitgekommen sind Inhalt und Referenzen — `SKILL.md`, beide READMEs,
`CHANGELOG.md`, `reference/`. Die Frontmatter-`name` sind unverändert; daran
hängt, ob Claude den Skill zieht. Die Prüfungen der drei Skills folgen in
Phase 2b; bis dahin laufen die Herkunftsrepos weiter und fahren ihre eigenen
Gates.

- **`ruff.toml` bekommt `[lint.per-file-ignores]` für `skills/*/reference/*.py`.**
  Gemessen beim Einzug: 31 der 32 Befunde in transports `patterns.py` waren
  F821 (undefinierter Name). Das ist kein Mangel, sondern der Zweck —
  Vorlagen-Code referenziert Namen, die erst im Zielserver existieren, und das
  Herkunftsrepo fährt aus genau diesem Grund `--ignore F821`. Die Ausnahme ist
  eng gefasst; der übrige Baum bleibt streng.
- **Der strengere Regelsatz hat sofort etwas gefunden:** unsortierte Importe in
  transports `patterns.py`, die dessen engeres
  `ruff check --extend-select E4,E7,E9,F` nie geprüft hat. Eine Zeile.
- **Die Wurzel-`SKILL.md` bleibt, wo sie ist.** Ein Umzug nach
  `skills/mcp-audit/` scheitert am Paketformat: `mcp-audit.skill` spiegelt den
  Repository-Baum, und `SKILL.md` muss an der Paketwurzel liegen. Die Wurzel
  IST der `mcp-audit`-Skill, `skills/` hält die drei Companions —
  ausführlich begründet in `skills/README.md`.

Noch nicht umgestellt: die Qualitätskette zählt weiterhin fünf Repos. Das ist
Phase 3b und in `docs/consolidation/MERGE-PLAN.md` unter 6.1 beschrieben.


### Geändert — die erste generische Prüffamilie ist zusammengelegt (Phase 2a)

`tools/gates/toolchain.py` trägt jetzt eine Implementierung des Ruff-Pin-Gates
für alle vier Skills der Kette. Vorher standen davon vier Fassungen
nebeneinander, und der einzige inhaltliche Unterschied war ein Dateiname:
Der Pin steht hier in `lint.yml`, in den drei Schwesterrepos in `ci.yml`.

- **`.github/workflows/…` ist Parameter** (`ci_workflow=`), nicht mehr fest
  verdrahtet. Ein Test fährt beide Schreibweisen gegen dieselbe
  Implementierung.
- **Zwei Verbesserungen aus `mcp-data-fidelity-skill` gelten jetzt überall:**
  dass die Pre-Commit-Hooks überhaupt noch da sind, und die Auflistung
  beschattender `ruff`-Binaries im Befund. Beides gab es nur dort, ohne dass
  jemand dagegen entschieden hätte.
- **`required_hooks` hat bewusst KEINE Vorgabe.**
  `mcp-transport-hardening-skill` führt begründet nur `ruff-format` — dort
  steht `select = []` in `ruff.toml`, und die CI prüft gezielt statt über den
  ganzen Baum. Eine Vorgabe wäre dort eine erfundene Zusage.
- **`tools/check_ruff_pin.py` und `tools/check_ruff_version.py` sind Hüllen
  geworden.** Der Einstiegspunkt des Pre-Commit-Hooks ist unverändert
  (`entry: python3 tools/check_ruff_pin.py`); die Logik steht eine Ebene
  tiefer. Ohne diesen Schritt wäre aus der Entdopplung eine Verdopplung
  geworden — die generische Fassung für die Suiten und die alte für den Hook.

Abgenommen gegen alle vier echten Bäume, jeder mit seinen eigenen Parametern:
acht Läufe, acht grün. Prüfungen nehmen `root` entgegen, das geht auch, bevor
ein Inhalt umzieht.

Betroffen: `tools/gates/`, `tools/suites/mcp_audit/toolchain.py`,
`tools/check_ruff_pin.py`, `tools/check_ruff_version.py`,
`tests/test_gates_toolchain.py`, `tests/test_audit_suite.py`. Kein Check
geändert, kein Verdikt gekippt — der Katalog steht unverändert bei 120.


### Geändert — ein Prüfgerüst statt vier (Zusammenführung, Phase 1)

Die fünf Gates dieses Repositories laufen nicht mehr über ein eigenes
`tools/checks/`, sondern über das gemeinsame `tools/harness/`, das in Phase 0
entstanden ist. Ihre Prüflogik ist unverändert; was sich ändert, ist wo sie
registriert werden und wie sie heissen.

- **Die Nummern bleiben.** Aus Check 1 bis 5 wird `audit/1` bis `audit/5` — die
  Zahl dahinter ist dieselbe. Die Registry trägt eine Suite-Spalte, damit vier
  Skills mit je eigener Nummerierung nebeneinander bestehen können, ohne dass
  eine davon umnummeriert werden muss.
- **`tools/suites/mcp_audit/`** hält die drei Prüfmodule; `tools/checks/`
  entfällt. `scripts/validate.sh` ruft `python -m tools.harness`,
  `release.yml` ruft `python -m tools.harness audit/5`.
- **Zwei Ebenen statt einer** beim Registrierungs-Gate: Fehlt ein Modul in der
  Importzeile seiner Suite, verschwinden dessen Prüfungen; fehlt die ganze
  Suite in `tools/suites/__init__.py`, verschwinden alle ihre auf einmal.
  `tests/test_audit_suite.py` hält jetzt beide Zeilen gegen das Verzeichnis.

Betroffen: `tools/harness/`, `tools/suites/`, `scripts/validate.sh`,
`.github/workflows/lint.yml`, `.github/workflows/release.yml`,
`tests/test_audit_suite.py` (aus `tests/test_checks_registry.py`),
`tests/test_skill_package.py`, `skill-manifest.txt`, beide READMEs. Kein Check
geändert, kein Verdikt gekippt — der Katalog steht unverändert bei 120.


### Hinzugefügt — `mcp-audit.skill`: der Skill als eine Datei, die man hochladen kann

Bis hierher gab es genau zwei Wege, diesen Skill zu benutzen: klonen und den
Slash-Command installieren, oder in `~/skills/` klonen. Beide setzen ein
Dateisystem voraus, auf das man Zugriff hat. **Claude Desktop und claude.ai
haben das nicht** — dort lädt man ein Paket hoch, und ein solches Paket gab es
nicht. Der dokumentierte Weg «Als Claude.ai-Skill (manuell)» beschrieb einen
`git clone`, der in einem Browser nichts bewirkt. Das Schwesterrepo
`raspberry-pi-ai-skill` liefert seine `.skill`-Datei seit Anfang an; hier fehlte
sie, ohne dass etwas darauf hinwies.

**Was dazukommt:**

- **`mcp-audit.skill`** im Repo-Root — ein ZIP mit 156 Einträgen: `SKILL.md`,
  alle 120 Checks samt `MANIFEST.txt`, Templates, Referenz-Dokumente und die
  Werkzeuge unter `tools/`. Zusätzlich als Release-Asset, damit der Link
  `releases/latest/download/mcp-audit.skill` in beiden READMEs trägt.
- **`skill-manifest.txt`** — die einzige Stelle, an der steht, was ins Paket
  gehört. Glob-Muster plus Ausschlüsse mit `!`, jeder Ausschluss mit Begründung.
- **`tools/build_skill.py`** und **`scripts/build-skill.sh`** — der Bau, in
  Python statt in `zip`: Die Testmatrix fährt `windows-latest`, und dort gibt es
  `zip` nicht. Die Shell-Datei ist eine dünne Hülle, wie `scripts/validate.sh`.
- **Check 5** in `tools/suites/mcp_audit/skill_archive.py` — hält das eingecheckte Archiv
  gegen die Quellen, bei jedem Push.
- **`.github/workflows/release.yml`** — hängt das Archiv an ein Tag, nachdem
  Check 5 grün war und ein Neubau bit-identisch herausgekommen ist.

**Das Paket spiegelt den Repository-Baum, es sortiert ihn nicht um.** Der
Unterschied zum Schwesterrepo ist keine Geschmacksfrage: Dort ist `SKILL.md`
Prosa, die auf Prosa verweist, und `references/` darf flach sein. Hier nennt
`SKILL.md` ausführbare Pfade (`python "$SKILL_BASE/tools/audit_init.py"`), und
die Werkzeuge hängen ihre eigene Baumwurzel in `sys.path`, um Geschwister zu
importieren. Jede Umsortierung bräche beides still — die Aufrufe stünden weiter
in der Prosa und liefen nicht mehr. Ein installiertes Skill ist deshalb ein
Teilbaum dieses Repositories.

**Warum Check 5 der eigentliche Beitrag ist.** Ein gebautes Artefakt
einzuchecken schafft eine zweite Stelle, an der derselbe Inhalt steht — genau
die Konstellation, aus der in diesem Katalog `DRIFT-003` entstanden ist. Ohne
Prüfung wäre der wahrscheinliche Verlauf: `checks/SEC-029.md` kommt dazu, alles
bleibt grün, das Release geht raus, und der Nutzer lädt ein Paket mit 120 Checks
herunter, während Badge und README 121 nennen. Sein Audit prüft einen Check
weniger **und sieht dabei vollständig aus** — die Fehlerklasse, gegen die
`OPS-004` steht. Dieselbe Regel gilt in `expand()`: Ein Muster ohne Treffer
bricht den Build ab, statt ein Paket ohne Katalog auszuliefern.

Verglichen werden Inhalte, nicht Bytes: Der Build ist zwar bit-identisch
reproduzierbar (fester Zeitstempel, feste Rechte, sortierte Reihenfolge), aber
die Kompressionsstufe hängt an der zlib des Systems. Ein Byte-Vergleich würde
zwischen zwei Python-Versionen rot, ohne dass sich am Paket etwas geändert hat.
Die Bit-Gleichheit prüft deshalb der Release-Workflow, wo genau eine Umgebung
läuft — dort ist sie eine Zusage, hier wäre sie eine Fehlerquelle.

Nicht im Paket: `tools/harness/`, `tools/suites/`, `scripts/`, die Workflows,
beide READMEs und
der CHANGELOG. Sie prüfen und beschreiben den Katalog, sie führen kein Audit
durch — in einem installierten Skill hätten sie keinen Gegenstand.

Betroffen: `skill-manifest.txt`, `mcp-audit.skill`, `tools/build_skill.py`,
`tools/skill_package.py`, `tools/suites/mcp_audit/skill_archive.py`,
`tools/suites/mcp_audit/__init__.py`, `scripts/build-skill.sh`,
`tests/test_skill_package.py`, `tests/test_audit_suite.py`,
`.github/workflows/release.yml`, `.github/workflows/lint.yml`, `.gitattributes`,
`SKILL.md`, `README.md`, `README.de.md`. Kein Check geändert, kein Verdikt
gekippt — der Katalog steht unverändert bei 120.

### Geändert — die Kettenzeile zu `mcp-transport-hardening-skill`

Sie stand auf **v2.2.0, dreizehn Regeln**; das Repo ist bei **v2.4.0, vierzehn**.
Nachgezogen wurde nicht die Zahl, sondern die Zuordnung — sie behauptet, durch
Lesen belegt zu sein, und hochzählen hätte diese Behauptung leer gemacht.

Zwei Zeilen sind gewandert, aus **verschiedenen** Richtungen:

- **Regel 14 → `OBS-008`.** Der Check ist unverändert und deckt jetzt trotzdem
  eine Regel, die es beim letzten Lesen nicht gab. Bewegt hat sich der
  Regelsatz des anderen Repos.
- **Regel 6 → `OPS-010`.** Der Check ist neu und ausdrücklich gegen die Lücke
  geschrieben, die jene Tabelle erklärt hatte — sein `pdf_ref` nennt sie. Hier
  hat sich dieser Katalog bewegt. Vorbehalt, der in die Zeile gehört:
  `OPS-010` ist `advisory`, ein Server kann ihn verfehlen und das Audit
  bestehen.

Ungedeckt bleiben damit dessen Regeln **2 und 7** (vorher 2, 6 und 7), teilweise
gedeckt **5 und 13**. Dass eine Kettenzeile aus beiden Richtungen altert und
keine davon sich von selbst meldet, steht jetzt neben der Tabelle — bisher war
nur die eine Richtung benannt.

Betroffen: `SKILL.md`, `README.md`, `README.de.md`. Kein Check geändert, kein
Verdikt gekippt.

## [v2.3.0] — 2026-08-08 — Was die Fixture behauptet, hat niemand gemessen

### Hinzugefügt — `DRIFT-008`: ein Live-Test muss die Quelle erreichen

`high`, `advisory`, `applies_when: tools_make_external_requests == true`. Der Katalog wächst auf **120 Checks**, `DRIFT` auf 7.

**Woher er kommt:** nicht aus dem BISTA-Ausfall, sondern aus der Fehldiagnose darüber. Fünf Läufe lang sah ein gestubbter Namensauflöser in der eigenen Testsuite wie ein Zertifikatsfehler der Quelle aus. Zwei Checks hätten es fangen müssen und taten es nicht: `DRIFT-005` fragt, ob die Live-Suite **läuft** — sie lief, fünfmal, mit Issue und Benachrichtigung. `OPS-010 b)` beschreibt den **Mechanismus** (globaler Monkeypatch auf ein fremdes Modul), fragt aber nach Mutationsabdeckung — auch grün. Niemand fragte, **ob dabei die Quelle angesprochen wurde**.

`SKILL.md` §2.6 sagt: Ein Live-Test, der nicht gelaufen ist, ergibt `todo`. `DRIFT-008` ergänzt den zweiten Fall, der genauso aussieht und schlimmer ist — er ist gelaufen, nur nicht gegen die Quelle. Läuft er grün, gilt ein ungeprüfter Vertrag als geprüft. Läuft er rot, erzeugt er einen **Befund über einen Dritten**, den niemand verschuldet hat.

Der Check verlangt dreierlei: die Ausnahme in jeder `autouse`-Fixture, die eine Aussenwirkung ersetzt; einen **suiteweiten** Wächter als Hook statt als Fixture (eine conftest-Fixture sähe den Stub weder beim Aufbau noch beim Abbau); und den echten Referenzwert, festgehalten beim Import statt im Test — sonst vergleicht der Wächter einen Stub mit sich selbst.

**Abgrenzung ausgeschrieben** gegen `DRIFT-005` (läuft sie?), `OPS-010 b)` (derselbe Mechanismus, anderes Kriterium) und `FID-003`/`FID-006` (dieselbe Form eine Ebene tiefer — dort im Server, hier im Werkzeug, das ihn prüft).

Die Nummer **007 bleibt verbrannt**: `DRIFT-007` wurde am 2026-08-07 zurückgezogen und ging in `FID-006` auf; eine wiederverwendete Nummer machte den Audit-Trail mehrdeutig.

**Gegenprobe, vier Mutationen — und eine, die zuerst nicht feuerte:**

| Mutation | Erwartet | Gemessen |
|---|---|---|
| `adoption: advisory` → `enforced` | fällt | **5 Tests** |
| `severity: high` → `medium` | fällt | **4 Tests** |
| aus `MANIFEST.txt` entfernt | fällt | **3 Tests** |
| `applies_when` → `always` | fällt | **0 Tests** ← Lücke |

Die vierte Mutation blieb grün, weil **jede** Profil-Fixture in `tests/test_applicability.py` eine externe Quelle hat — beide Ausdrücke liefern dort dasselbe. Eine Reichweite, die von keinem Test gehalten wird, wandert beim nächsten Refactoring nach `always` und färbt Server rot, die gar keine Quelle abfragen. Geschlossen mit `TestDrift008OnlyBitesServersWithASource`, das den Ausdruck **aus der Katalogdatei** liest statt aus einem Literal; danach fällt auch diese Mutation. Umkehrprobe: unverändert **1257 grün**.

### Gefunden — der «TLS-Mismatch» war unser eigener Teststub

Drei Sonden, und jede hat eine Erklärung erledigt statt eine bestätigt.

| | Aufbau | Ergebnis |
|---|---|---|
| **1** | `-k test_live_bista_api_letzi`, sonst nichts | `1 failed` — **derselbe Mismatch, ohne jeden Vorgänger** |
| **2** | `-k "dns_hiccup or letzi"` | Vorgänger 502, `letzi` Mismatch |
| **3** | derselbe Tool-Aufruf, **ohne pytest** | alle vier Zustände `TLS ok`, kein Mismatch |

Sonde 1 tötet die Reihenfolge-Vermutung, Sonde 3 die Import-Vermutung samt Aufrufpfad. Übrig blieb die Differenz zwischen einem pytest-Lauf und einem nackten Skript — und die steht in `tests/test_server.py`: eine `autouse`-Fixture stubbt `getaddrinfo` auf **`8.8.8.8`**, damit die Unit-Tests hermetisch bleiben, und nimmt Live-Tests **nicht** aus. Der einzige Live-Test jener Datei verband sich also nach `8.8.8.8:443` mit SNI `www.bista.zh.ch`. Google antwortet mit einem Zertifikat für `dns.google`.

Nachgemessen: `http_client` macht `import socket`, also **ist** `http_client.socket` das Modulobjekt — der Stub wirkt prozessweit, auch für anyio, über das httpx verbindet.

**Der «TLS-Mismatch» war nie ein Befund über BISTA.** Behoben in [`zh-education-mcp#48`](https://github.com/malkreide/zh-education-mcp/pull/48), zusammen mit einem Wächter, der jeden Live-Test mit gestubbtem Auflöser abbricht — in jeder Datei. Das Portfolio ist geprüft: nur dieses Repo trägt das Muster.

**Zwei Lehren für den nächsten Durchlauf:**

1. **Ein Befund über eine fremde Quelle braucht einen Messpunkt, der die Quelle erreicht.** Zwischen «BISTA liefert ein falsches Zertifikat» und «unser Stub lenkt auf 8.8.8.8 um» liegen fünf Läufe, ein zurückgezogener Beleg, ein Diagnoseschritt und drei Sonden — die Frage war von Anfang an dieselbe.

2. **Ein Live-Test, der gegen einen Stub läuft, ist ein Live-Test nur dem Namen nach.** Er prüft nichts und behauptet alles: dieselbe Form wie ein leeres Suchergebnis, das wie eine Antwort aussieht — die Form, gegen die `FID-003` und `FID-006` geschrieben sind —, nur eine Ebene tiefer, nämlich im Werkzeug statt im Server. Ein Katalog, der Live-Tests als Beleg verlangt (§2.6), muss auch verlangen, dass sie live sind.

An der Zahl ändert das nichts: `FID-006` bleibt bei **0 von 42**, `zh-education-mcp` auf `todo`, §5 feuert weiter nicht. Der Ausfall der Quelle bleibt, was er war — 502 auf allen sechs Endpunkten bei 200 auf der Startseite, rund zwölf Stunden.

**Gegenprobe: weiterhin keine möglich, erneut gemessen** — den neuen Abschnitt entfernt, Suite läuft unverändert grün durch.

### Geändert — das Zertifikat ist geprüft, und der Befund zeigt jetzt auf die eigene Suite

Der Diagnoseschritt aus [`zh-education-mcp#45`](https://github.com/malkreide/zh-education-mcp/pull/45) ist gebaut und lief zum ersten Mal. Er beantwortet die Frage, die von aussen nicht zu beantworten war.

**Das Zertifikat der Quelle ist gültig.** DigiCert Global G2, `O = Kanton Zürich`, `CN = www.bista.zh.ch`, SAN passt, gültig bis Dezember 2026, Hostnamen-Prüfung bestanden. Gemessen um 08:22:48 UTC vom Runner aus, mit `ip=193.246.68.83` statt `127.0.0.1` — also ohne Zwischenstopp, im Unterschied zu der Messung, die diese ersetzt. «Die Quelle liefert ein falsches Zertifikat» ist damit erledigt.

**Der Ausfall ist sauber am Ursprung belegt**, ohne Proxy: Startseite 200, alle sechs Endpunkte 502. Rund elf Stunden.

**Und der Mismatch zeigt jetzt auf uns.** Der Test scheiterte um 08:22:35–08:22:47, das `openssl` derselben Maschine bekam **eine Sekunde später** das gültige Zertifikat. Dazu drei Läufe, drei Mismatches, immer derselbe Test, immer der letzte — zu deterministisch für eine flatternde Quelle. Eine naheliegende Erklärung ist geprüft und **verworfen** (der Egress-Guard pinnt keine IP; die SNI stimmt). Auffällig bleibt die Reihenfolge: unmittelbar davor läuft der einzige Live-Test, der `getaddrinfo` patcht.

Das trennende Experiment ist benannt und der Sondenmodus dafür gebaut ([`zh-education-mcp#46`](https://github.com/malkreide/zh-education-mcp/pull/46)) — mit der Regel, dass ein gefilterter Lauf das Issue nie anfasst, auch nicht wenn er grün ist: Ein Teil der Suite, der durchläuft, ist keine Suite, die durchgelaufen ist.

**Die Lehre, die in den nächsten Durchlauf gehört:** Ein Befund über eine fremde Quelle braucht einen Messpunkt, der die Quelle erreicht. Zwischen «BISTA liefert ein falsches Zertifikat» und «unsere Suite erzeugt einen Verbindungsfehler» liegen drei Läufe, ein zurückgezogener Beleg und ein gebauter Diagnoseschritt — und die Frage war von Anfang an dieselbe.

An der Zahl ändert das nichts: `FID-006` bleibt bei **0 von 42**, `zh-education-mcp` auf `todo`, §5 feuert weiter nicht.

**Gegenprobe: weiterhin keine möglich, erneut gemessen** — den neuen Abschnitt entfernt, Suite läuft unverändert grün durch. `docs/re-audit-queue.md` ist von keinem Test bewacht.

### Korrigiert — der TLS-Befund im BISTA-Eintrag, und eine Messung, die nichts gemessen hat

Der Eintrag von heute früh führte einen TLS-Hostname-Mismatch als «einmal beobachtet, nicht reproduziert» und hielt ihm entgegen, die Nachmessung aus der Audit-Sitzung melde `ssl_verify_result=0`. Beides ist falsch, und der zweite Punkt ist der schwerwiegendere.

**Reproduziert.** Ein zweiter Live-Lauf (31246130572, 07:25–07:31 UTC) zeigt denselben Fehler im selben Test mit demselben Wortlaut. Nebenbei hat die Ausfallform gewechselt, ohne dass sich die Bilanz bewegt: Lauf 1 zählte 10 × `502` und 3 × `TimeoutError`, Lauf 2 **0 × 502 und 13 × TimeoutError** — beide Male 14 gefallen, 1 grün, und beide Male kein einziger Fehlschlag an einem Feldnamen.

**Die Gegenevidenz war keine.** `curl` aus dieser Umgebung meldet `tls=0` — aber auch `remote_ip=127.0.0.1`. Der Handschlag endet am Agent-Proxy, der mit eigener CA neu signiert; das Zertifikat der Quelle bekommt diese Umgebung nie zu sehen. Die Zahl belegt, dass der Proxy sich korrekt ausgewiesen hat, und sonst nichts. Sie hat der Runner-Beobachtung nie widersprochen.

Das ist dieselbe Fehlerklasse wie der Helfer-Blindfleck des Sweep-Werkzeugs und die selbstzitierenden Docstrings, nur eine Ebene tiefer: Nicht das Werkzeug hat falsch gezählt — der **Messpunkt lag nicht dort, wo die Frage war**. Die Zeile steht deshalb als eigener, ausdrücklich zurückgezogener Eintrag in der Herkunftstabelle statt gelöscht zu werden.

**Was der Vorbehalt nicht trifft:** die HTTP-Aussage. Die 502-Antwort trägt `server: Microsoft-IIS/10.0` und einen 1477-Byte-HTML-Körper — das ist der Ursprung, keine Fehlerseite des Proxys —, und Lauf 1 hat dieselben 502 ohne jeden Proxy gesehen. Der Ausfall bleibt doppelt belegt; nur die TLS-Aussage der Sitzung ist wertlos.

Ebenfalls gestrichen: «DNS steht, **TLS steht**, die Anwendung dahinter antwortet nicht» — der mittlere Satzteil war von derselben untauglichen Messung getragen.

Offen und ausdrücklich als offen benannt: Was der Runner auflöst und welches Zertifikat er bekommt, ist von hier aus nicht feststellbar. Klären würde es ein Diagnoseschritt im Live-Workflow, der bei einem Verbindungsfehler Adresse und `subject`/`SAN` protokolliert. Der ist **nicht gebaut**.

Am Katalog ändert das nichts: `FID-006` steht weiter auf **0 von 42**, `zh-education-mcp` auf `todo`, §5 feuert weiter nicht.

**Gegenprobe: weiterhin keine möglich, erneut gemessen statt angenommen** — den korrigierten Abschnitt entfernt, Suite läuft unverändert mit 1225 grün durch. `docs/re-audit-queue.md` ist von keinem Test bewacht.

### Dokumentiert — der Ausfall von `bista.zh.ch`, und warum `FID-006` deshalb auf 0 steht

`zh-education-mcp` hat mit PR #43 alles implementiert, was `FID-006` verlangt — die gelesenen Felder erklärt, auf dem ersten Eintrag bestätigt, an der Abrufstelle verdrahtet, 18 Unit- und 12 Live-Tests. Es fehlt genau ein Kriterium, und das lässt sich nicht durch Programmieren herstellen: die Erklärung gegen eine **echte** Antwort halten.

`www.bista.zh.ch` liefert seit dem 2026-08-07, 21:24 UTC auf allen sechs OGD-Endpunkten **502**, während die Startseite mit 200 antwortet. Ein manuell gestarteter Live-Lauf auf einem GitHub-Runner am 2026-08-08 sieht dasselbe: 15 Tests eingesammelt, 14 gefallen — 10 mit 502, 3 mit `TimeoutError`, 1 beim Verbindungsaufbau. **Kein einziger Fehlschlag betrifft einen Feldnamen.** Grün blieb allein der Test, der den Host auflöst, ohne ihn abzurufen.

Der Runner-Lauf ist die Messung, die zählt: Die Sitzungs-Messungen gehen alle über denselben Proxy-Ausgang, der Runner über einen anderen. Der Ausfall liegt bei der Quelle, nicht am Messaufbau.

Nach `SKILL.md` §2.6 ist ein Live-Test, der nicht gelaufen ist, kein bestandener Test. `zh-education-mcp` steht deshalb auf `todo`, und die Zeile «erfüllen den Check» in `checks/FID-006.md` bleibt bei **0 von 42**. Die Zahl wäre sonst genau die Sorte Zahl, gegen die dieser Check geschrieben ist: eine, die erfüllt aussieht, weil niemand nachgesehen hat.

**Was das für die Promotion bedeutet, und das ist der eigentliche Ertrag.** Das Kriterium «gegen eine echte Antwort halten» ist als einziges in `FID-006` **nicht auf Zuruf erfüllbar** — es hängt an der Verfügbarkeit eines Dritten. Auf `enforced` gehoben verlöre ein Server seine Produktionsreife, weil seine Quelle ein Wochenende lang aus ist, und ein Gate, das das tut, wird abgeschaltet statt befolgt. Wer promoviert, muss vorher entscheiden: ein Höchstalter für den letzten grünen Lauf, oder eine ausdrückliche Ausnahme für belegte Ausfälle der Quelle.

§5 feuert nicht — kein Auslöser kennt den Ausfall einer Quelle, und kein bestandenes Audit wird dadurch ungültig. Der Eintrag steht in `docs/re-audit-queue.md` aus demselben Grund, aus dem dort `v2.2.0` einen Abschnitt hat, in dem nichts feuert.

**Gegenprobe: keine — und das ist der Befund, nicht die Auslassung.** Geprüft statt angenommen: Kein Test in `tests/` liest `docs/re-audit-queue.md`; die Datei ist unbewacht, im Unterschied zur `Stand:`-Zeile in `docs/roadmap.md`, die `test_roadmap_counts.py` festhält. Eine Mutation hätte hier nichts zu fällen. Geprüft wurde stattdessen die Behauptung selbst: der Job-Log des Laufs Zeile für Zeile zugeordnet, die 502er nachgemessen, und die eine TLS-Auffälligkeit ausdrücklich **nicht** zum Befund erklärt, weil sie einmal auftrat und die Nachmessung ihr widerspricht.

### Geändert — `FID-006` zum zweiten Mal nachgemessen: drei Runden, drei Server

Die Fremdquellen-Nachlese ist durch — fünf weitere PRs über GeoAdmin, LINDAS SPARQL, Dodis Solr und die zwei Ebenen unter einem bereits bestätigten CKAN-`result`, dazu die Schreibweisen-Normalisierung in `swisstopo-mcp`. Die Zahlen im Check und in der Warteschlange sind nachgezogen.

| | Erhebung | nach dem CKAN-Sweep | jetzt |
|---|---:|---:|---:|
| mit mindestens einem stillen Root-Default | 28 | 27 | **25** |
| mit eigenem **Struktur**-Fehlertyp | 0 | 7 | 7 |
| Wurzelpfad irgendwo mit einem Raise bestätigt | 3 | 10 | 10 |
| normalisieren an der Parse-Grenze | 1 | 1 | **2** |
| **erfüllen den Check** | 0 | 0 | **0** |

**Drei Reparatur-Runden, und die Zeile, auf die es ankommt, steht unverändert auf null.** Das ist die Auskunft dieses Checks, kein Scheitern der Runden: Repariert wurden Pfade — acht CKAN-Server, drei Fremdquellen, zwei Ebenen darunter, eine Normalisierung. Bewegt hat sich die Serverzahl um drei (`swiss-democracy-mcp`, `wsl-envidat-mcp`, `swiss-transport-mcp` haben ihren letzten stillen Default verloren).

Ein Server erfüllt den Check erst, wenn er die **gelesenen Felder** bestätigt und sie gegen eine **echte** Antwort hält. Keine der drei Runden hat das angefasst, und kein Mass an Wurzelpfad-Reparatur erreicht es. Die Ausstiegsbedingung in `tests/test_adoption_stage.py` steht deshalb unverändert — jetzt zum dritten Mal unbewegt.

**Zwei Befunde aus den Runden, die in den nächsten Durchlauf gehören:**

1. **Der Fehler wandert nach unten.** Zwei der sieben Fundstellen der letzten Runde waren Reste des CKAN-Sweeps selbst: Er bestätigte `result` und hörte dort auf, während die Formatierer eine Ebene tiefer weiterlasen. Wer eine Ebene schliesst, muss die nächste mitprüfen.

2. **Die Trefferquote des Scans ist schlecht, und das ist keine Panne.** 17 Fundstellen nachgelesen, **7** echte Befunde, **10** keine: ein `error`-Zweig im eigenen Aggregat, ein echtes Optionalfeld einer CKAN-Zeile, das eigene Ergebnis-Dict, eine bereits bestätigte Struktur. Ein Default ist nur dort ein Fehler, wo die Abwesenheit ein **Irrtum des Lesers** ist und keine **Aussage der Quelle**. Ein Scan, der 10 von 17 falsch anklagt, ist als Leseliste brauchbar und als Urteil unbrauchbar — und genau das ist der Grund, warum dieser Check `code_review` als Modus führt und nicht `automated`.

**Gegenprobe geführt**, Mutation plus Umkehrprobe: `FID-006` auf `enforced` gehoben, während die Tabelle weiter null sagt → **6 Tests fallen**, darunter der Wächter; `enforced` **mit** einer von null verschiedenen Zahl bleibt grün. Der Wächter greift also auch auf der jetzt **vierspaltigen** Tabelle — bei jeder Erweiterung der Spalten die Stelle, an der er still aussetzen könnte.

### Geändert — `swisstopo-mcp` präzisiert: kein stiller Ausfall, aber ein Befund

Der Portfolio-Durchlauf zu `FID-006` meldete: «`swisstopo-mcp` liest dasselbe Feld in zwei Schreibweisen — `identDN` und `IdentDN` — in einem Server. Das ist die BISTA-Form, heute, in Produktion.» Der Eintrag steht weiter unten in diesem Abschnitt und **war zu stark**.

Beim Nachlesen vor der Behebung: Der Server fängt **beide** Schreibweisen bereits ab, `entry.get("identDN") or entry.get("IdentDN")`. Es gab dort keinen stillen Ausfall. Was es gab, ist eine handgeschriebene Alternation je Lesestelle, über vier Felder hinweg — `egrid`/`EGRID`, `number`/`Number`, `identDN`/`IdentDN`, `municipality`/`MunicipalityName`.

Der Befund bleibt einer, aber ein anderer, und er ist genau der, für den Pass-Pattern B geschrieben ist: Die Quelle hält ihre Schreibweise nachweislich nicht stabil — der bestehende Testdocstring des Servers sagt es selbst, «cantonal endpoints disagree on the casing» —, und die Antwort darauf sind vier Annahmen, die alle **heute** stimmen, statt einer Normalisierung an der Parse-Grenze.

**Warum das hier steht und nicht stillschweigend in der Formulierung verschwindet.** Ein Durchlauf, dessen Befunde sich beim Nachlesen als schwächer erweisen, ist genau der Fall, den `OPS-004` meint: Wer nur die Formulierung glättet, hat den Katalog korrigiert, aber nicht die Methode. Die Zahlen des Durchlaufs sind davon unberührt — `swisstopo-mcp` zählte auch vorher unter «verdrahtet mindestens einen gemischt geschriebenen Feldnamen fest», und das stimmt weiterhin.

Behoben in [`swisstopo-mcp#62`](https://github.com/malkreide/swisstopo-mcp/pull/62): `_lower_keys()` senkt die Schlüssel an genau einer Stelle, die Ausgabeschlüssel behalten ihre eigene Schreibweise, und `gemeindename` bleibt von `municipality` getrennt — normalisiert wird die Schreibweise, nicht die Identität des Namens.

### Geändert — `FID-006` nachgemessen: sieben Reparaturen, eine Zahl Bewegung

Der CKAN-Sweep hat sieben Server umgestellt (`wsl-envidat`, `swiss-energy`, `swiss-electricity`, `swiss-democracy`, `swiss-transport`, `swiss-cultural-heritage`, `seco-labor`). Alle acht CKAN-Server bestätigen ihren Wurzelpfad jetzt. Die Zahlen im Check und in der Warteschlange sind nachgezogen.

| | Erhebung | jetzt |
|---|---:|---:|
| mit mindestens einem stillen Root-Default | 28 | **27** |
| mit eigenem **Struktur**-Fehlertyp | 0 | **7** |
| Wurzelpfad irgendwo mit einem Raise bestätigt | 3 | **10** |
| **erfüllen den Check** | 0 | **0** |

**Sieben Reparaturen, und die Gesamtzahl bewegt sich um eins.** Das ist die Aussage, nicht die Enttäuschung: Nur `swiss-democracy-mcp` hat seinen **letzten** stillen Default verloren. Die übrigen sechs bedienen weitere Quellen mit demselben Idiom — GeoAdmin `find`/`identify`, AMSTAT-Zeilen, die Ebene unter dem inzwischen bestätigten `result`. Eine Kohorte zu reparieren repariert **einen Pfad**, nicht **einen Server**, und die Gesamtzahl misst Server.

Die Stufe bleibt `advisory`. Die beiden Kriterien, die niemand erfüllt, hat der Sweep nicht berührt: die gelesenen Felder auf dem ersten Eintrag bestätigen, und Struktur oder Feldnamen gegen eine **echte** Antwort halten. Die Ausstiegsbedingung in `tests/test_adoption_stage.py` ist entsprechend neu formuliert — sie zeigt jetzt auf die Felder, nicht mehr auf die CKAN-Kohorte.

**Zwei Messfallen, dieselbe Klasse, beide beim Nachmessen aufgelaufen:**

1. **Die Reparatur bringt ihre eigene Begründung mit.** Die neuen Docstrings zitieren `data.get("result", {})` wörtlich, und ein Textzähler liest das als unveränderten Befund — die erste Nachmessung ergab deshalb wieder 28. Erst mit entfernten Kommentaren und Docstrings kommt 27 heraus. Dieselbe Falle wie beim `OPS-009`-Zähler und beim Quelltext-Test in `swiss-transport-mcp`.

2. **Das Messwerkzeug sieht Bestätigungen in Helfern nicht.** `tools/sweeps/fid006_sweep.py` meldete nach dem Sweep unverändert 13 Repos mit einem Wurzelpfad-Guard, obwohl sieben dazugekommen sind: Seine Taint-Analyse beginnt am Parse-Aufruf, die neuen Bestätigungen sitzen aber in Helfern, die die Antwort als *Parameter* bekommen. Das ist der Helfer-Blindfleck, der in diesem Portfolio schon zweimal zugeschlagen hat — im `reference_drift_probe` des Auditors und in der ersten Fassung dieses Skripts. Die **10** oben ist von Hand ausgezählt, Klasse **und** Aufrufstelle je Server geprüft; die Einschränkung steht jetzt im Kopf des Skripts, damit die nächste Lesung nicht «nichts verbessert» meldet.

**Gegenprobe geführt**, zwei Mutationen plus die Umkehrprobe: auf `enforced` gehoben, während die Tabelle weiter null sagt (6 Tests fallen, darunter der Wächter aus dem letzten Release) · Abschnitt «Stand im Portfolio» entfernt (2) · und die Umkehrprobe — `enforced` **mit** einer von null verschiedenen Zahl bleibt grün. Der Wächter greift also auch auf der neuen zweispaltigen Tabelle und bleibt einseitig.

### Geändert — `FID-006` ist scharf über das Portfolio gelaufen: 0 von 42

Der Check war `advisory` mit der Begründung «bis ein Durchlauf sagt, wie viele Server die Antwortstruktur bestätigen». Der Durchlauf hat stattgefunden. 43 Repos, **42 anwendbar** (`swiss-public-data-mcp` hat keine `pyproject.toml` und keinen Server — das ist das Portfolio-Meta-Repo).

| Hälfte A — Struktur bestätigen | von 42 | | Hälfte B — Feldnamen | von 42 |
|---|---:|---|---|---:|
| stiller Default auf dem Wurzelpfad | **28** | | gemischte Schreibweise fest verdrahtet | **28** |
| Wurzelpfad mit einem Raise bestätigt | 3 | | an der Parse-Grenze normalisiert | **1** |
| eigener **Struktur**-Fehlertyp | **0** | | Feldnamen gegen die echte Antwort gehalten | **0** |
| gelesene Felder auf dem ersten Eintrag bestätigt | **0** | | | |

**Erfüllen den Check: 0 von 42.** Die Stufe bleibt deshalb `advisory`. Das ist die andere Entscheidung als bei `ARCH-014`, und der Unterschied ist der Grund: Dort waren es sechs benannte Server mit je derselben dreizeiligen Behebung — ein bewusst akzeptierter Rückstand nach §2.3 Schritt 3. Hier ist der Rückstand das ganze Portfolio, und ein Gate, das jeden Server rot färbt, wird abgeschaltet statt befolgt.

**Der Durchlauf hat trotzdem geliefert, wofür er gebraucht wurde: Das Kriterium ist schneidbar.** Acht Server sprechen mit CKAN und prüfen alle brav das `success`-Envelope — und dann trennt sie eine Zeile. `zurich-opendata-mcp` schreibt `data["result"]` und scheitert laut auf einem fehlenden Wurzelschlüssel; die anderen **sieben** schreiben `data.get("result", {})` und machen aus jeder Formänderung eine Leermenge. Dieselbe Quelle, dasselbe Envelope, entgegengesetztes Verhalten. Ein Kriterium, das die beiden nicht auseinanderhält, wäre nicht durchsetzbar; dieses tut es. Der Check verlässt `advisory`, wenn die acht CKAN-Server nachgezogen haben — eine gemeinsame Form, eine gemeinsame Behebung.

**Zwei Funde, die nur das Lesen von Hand ergeben hat:**

- `swisstopo-mcp` liest **dasselbe Feld in zwei Schreibweisen**, `identDN` und `IdentDN`, in einem Server. Das ist die BISTA-Form aus dem Belegfall — heute, in Produktion, ohne dass etwas rot ist.
- `swiss-courts-mcp` hat die Fehlerklasse ohne diesen Check erkannt. Sein `UpstreamBlockedError` fängt den Bot-Schutz von entscheidsuche.ch, der mit **HTTP 200** und einem anderen JSON-Körper antwortet; der Docstring begründet das mit «Ohne Erkennung läse sich das wie `total == 0` (stille Leere)». Das ist `FID-006` in eigenen Worten.

**Und die aus `DRIFT-007` übernommene Zahl hält.** «Acht CSV-lesende Server, sieben verdrahten die Schreibweise fest, einer normalisiert» stand bisher als übernommene Angabe in der Advisory-Begründung. Nachgemessen: es sind genau diese acht, und `zh-education-mcp` ist der eine.

**Drei Korrekturen am Messwerkzeug, jede hat die Zahlen bewegt** — sie stehen im Kopf des Skripts und in der Warteschlange, weil eine Zahl ohne ihre Fehlversuche nicht nachvollziehbar ist: ein Zeilen-Grep setzte ein Dutzend Repos wegen `scripts/check_version_sync.py` auf die Leseliste (ein Skript, das eine Lockfile liest, ist kein Server, der seine Quelle liest); Argument-Validierung (`if not search_term.strip(): raise`) zählte als bestätigter Wurzelpfad; und Taint nur innerhalb einer Funktion sah in neunzehn Repos «kein einziger Feldzugriff», weil die vorherrschende Form hier ein `_get_json()`-Helfer ist, der `resp.json()` zurückgibt, während die Aufrufer die Felder lesen. Ebenso korrigiert: die dreizehn `Upstream*Error`-Klassen sind **keine** Struktur-Fehlertypen — von Hand gelesen betreffen alle die Erreichbarkeit.

**Ein neuer Wächter, und bewusst nur einer.** Die Zahlen selbst sind **nicht** gepinnt: Sie sind eine Momentaufnahme, und ein reparierter Server würde einen Test rot machen — der sicherste Weg, einen Wächter zu löschen. Gepinnt ist der Widerspruch: `tests/test_catalog_criteria.py` lässt `FID-006` nicht `enforced` werden, solange die eigene Tabelle «0 erfüllen den Check» sagt. Wer promoviert, misst vorher neu.

**Gegenprobe geführt**, drei Mutationen plus eine Umkehrprobe: auf `enforced` gehoben ohne neue Messung (6 Tests fallen, darunter der neue) · Abschnitt «Stand im Portfolio» entfernt (2) · Ergebniszeile aus der Tabelle gestrichen (1) · und die Umkehrprobe — `enforced` **mit** einer von null verschiedenen Zahl bleibt grün, der Wächter ist einseitig und blockiert die Promotion nicht grundsätzlich.

### Geändert — `FID-006` übernimmt die Feldnamen, `DRIFT-007` wird zurückgezogen

`DRIFT-007` («Feldnamen sind Teil des Vertrags») stand vier Tage im Katalog und war nie in einem Release. Er geht in `FID-006` auf. Der Katalog schrumpft von 120 auf **119 in zwölf Kategorien**, 24 davon `advisory`; `DRIFT` hat wieder 6 Checks, `FID` behält 7.

**Der Grund ist nicht Sparsamkeit, sondern Doppelbefund.** Beide Checks prüfen dasselbe Objekt — die Namen, die der Code an der Antwort anfasst —, haben dieselbe Ursache (der Leser nimmt eine Form an, die er nie bestätigt) und dieselbe Testgrenze (der Mock trägt die Annahme und bestätigt sie dauerhaft). Ihre Pass-Kriterien mussten einander zitieren: `DRIFT-007`s Weg B war «dann greift `FID-006`». Zwei Checks, die sich gegenseitig als Ausweg nennen, sind ein Check mit zwei Abschnitten — und über 43 Server wären sie ein Befundpaar auf derselben Datei gewesen, das niemand einzeln abarbeitet.

**Was `FID-006` dabei gewonnen hat, ist mehr als eine Umbenennung.** Der Check verlangte bisher **bestätigen**: gelesene Felder gegen die echte Antwort halten, bei Abweichung laut scheitern. Für die BISTA-Quelle des Belegfalls ist das nicht genug, und `DRIFT-007` war deswegen überhaupt entstanden — vier der sechs genutzten Endpunkte schreiben klein, zwei gross, zwei mischen **innerhalb einer Kopfzeile**. Wer dort pro Endpunkt streng auf die heute geltende Schreibweise prüft, hat sechs korrekte Prüfungen und scheitert beim nächsten Wechsel genauso vollständig — nur laut statt leise. Deshalb ist **Normalisieren an der Parse-Grenze** jetzt ein eigenes Pass-Kriterium von `FID-006` und nicht nur ein Vorschlag: Bestätigen sagt, dass der Ausfall auffällt; Normalisieren, dass er nicht eintritt.

Konkret trägt `FID-006` jetzt:

- den zweiten Belegfall (`zh-education-mcp` / BISTA, 2026-08-03: `Schulgemeinde` → `schulgemeinde`, vier von sechs Datensätzen still ausgefallen, acht Tools betroffen, **alle Unit-Tests grün**),
- Pass-Pattern B (`_normalise_keys` an der Stelle, an der die Rohzeile entsteht) neben dem bisherigen Pass-Pattern A,
- vier zusätzliche Pass-Kriterien (keine gewechselte Schreibweise fest verdrahtet · Normalisierung an **genau einer** Stelle mit begründendem Docstring · normalisiert wird die Schreibweise, nicht die Identität des Namens · die Gegenprobe läuft zusätzlich gegen die jeweils andere Schreibweise),
- fünf zusätzliche Common-Failure-Zeilen, darunter die, die den Preis der Zusammenlegung benennt: **nur die Hülle bestätigt und die Schreibweise fest verdrahtet ist hier nicht grün**,
- einen erweiterten Titel — «Antwortstruktur **und Feldnamen** bestätigen, bevor gezählt wird». Ein Auditor, der im Manifest nur «Antwortstruktur» liest, sucht sonst nach einem eigenen Check für Feldnamen, und es gibt keinen mehr.

**Gegen stilles Verschwinden gepinnt.** Eine Zusammenlegung ist eine Löschung, wenn niemand prüft, dass das Übernommene bleibt — und keiner der bestehenden Wächter kann «`FID-006` deckt die Schreibweise» von «`FID-006` ist wieder wie vorher» unterscheiden: Beides parst, beides zählt als ein `FID`-Check, beides lässt alle Zahlen stimmen. `tests/test_catalog_criteria.py` hält deshalb drei Eigenschaften fest: dass der Titel beide Hälften nennt, dass der BISTA-Beleg im Text steht, und — die tragende — dass das Normalisierungs-Kriterium existiert.

**`OPS-009` zählt jetzt richtig.** Seine Tabelle «was ein Handmock nicht bemerken konnte» nannte vier Checks; es sind drei, weil zwei der vier Fundstücke jetzt in derselben Datei stehen. Die Fundstücke bleiben vier — geändert hat sich, wie viele Checks sie tragen.

**§5-Prüfung.** Die Rücknahme von `DRIFT-007` feuert **nicht**: Der Check war nie in einem Release, kein Audit hat je gegen ihn gemessen, und §5b nennt die Gegenrichtung (Reichweite verengt) ausdrücklich als CHANGELOG-Sache. Die Verschärfung von `FID-006` **feuert nach §5c** und kippt trotzdem kein Verdikt, weil der Check `advisory` ist. Beides steht mit Begründung in [`docs/re-audit-queue.md`](docs/re-audit-queue.md).

**Gegenprobe geführt**, sechs Mutationen, jede schlägt an: `DRIFT-007` zurück in den Katalog gelegt (26 Tests fallen) · Normalisierungs-Kriterium aus `FID-006` gestrichen (1) · Titel auf den alten Wortlaut zurückgedreht (1) · BISTA-Beleg entfernt (1) · `FID-006` auf `enforced` gehoben (5) · `FID-006` aus dem Advisory-Satz beider READMEs gestrichen (2).

### Geändert — `ARCH-014` sagt jetzt, was ein Server ohne Wiederholung bekommt

`ARCH-014` fragt, **was** wiederholt wird, **wie schnell** und **wie lange**. Was ein Server bekommt, der **gar nicht** wiederholt, stand nirgends.

Solange die Stufe `advisory` war, kostete das nichts. Seit der Promotion am 2026-08-03 entscheidet das Verdikt über Production-Readiness — und ein Durchlauf über alle 43 Portfolio-Server am 2026-08-07 fand **15** ohne jeden Wiederholungspfad. Ein enforced Check, dessen Ausgang für ein Drittel des Portfolios von einer Auslegung abhängt, ist kein Check, sondern eine Meinungsverschiedenheit mit Blockierrecht.

**Die Kriterien zeigten in beide Richtungen.** «Wiederholt wird auch bei Netzwerkfehlern und Timeouts» liest sich als Pflicht zu wiederholen; die übrigen acht sind vakuum-erfüllt, wenn nichts wiederholt. Zwei Auditoren, zwei Verdikte, derselbe Server.

**Die Regel: Abwesenheit ist ein `pass`.** Jeder Schaden, den dieser Check benennt — Retry-Sturm im Gleichtakt, Weg auf die Sperrliste, Last ohne Empfänger, multiplikative Stapelung —, setzt eine Wiederholung voraus. Ein Server, der nie wiederholt, verursacht keinen davon; gemessen an dem, wogegen dieser Check steht, ist er der ideale Gast. Was er stattdessen hat (ein Verbindungsabriss wird zum harten Tool-Fehler), ist laut, ehrlich und beim Aufrufer sichtbar — eine Frage der **Robustheit**, nicht der Höflichkeit gegenüber der Quelle. Sie hier mitzuverhandeln hiesse, den Check zwei Dinge messen zu lassen: das Signal, das §2.5 als Grenze zum eigenen Check nennt.

**Drei Bedingungen, und die zweite ist die tragende:**

1. Die Abwesenheit ist **festgestellt**, nicht angenommen — sonst `todo` nach §2.6.
2. **Die Transport-Ebene zählt mit.** `httpx.AsyncHTTPTransport(retries=3)`, `urllib3.Retry`, `HTTPAdapter(max_retries=…)` **sind** ein Wiederholungspfad, und zwar der schlechteste: ohne Jitter, ohne `Retry-After`, ohne Budget, von niemandem entworfen. Ein Server mit gesetzten Transport-Retries und ohne eigene Schleife hat keine fehlende Politik, sondern eine ungeschriebene — das ist ein **`fail`**.
3. Der Fehlerpfad bleibt erkennbar (`FID-003`).

**Re-Audit-Auslöser nach §5.** Die Abwesenheitsregel **feuert nicht**: §5 kennt keinen Auslöser für eine Lockerung, und sie kann kein `production_ready: true` ungültig machen. Bedingung 2 ist dagegen eine echte Verschärfung (§5b/c) und **feuert** — trifft aber gemessen **niemanden**: Von den 15 Servern ohne Schleife setzt **keiner** Transport-Retries. Das steht als eigener Block in [`docs/re-audit-queue.md`](docs/re-audit-queue.md), weil der Unterschied zwischen «geprüft und niemand betroffen» und «nicht geprüft» genau der ist, den §2.6 eine Ebene höher meint.

**Und die Zahlen im Check sind korrigiert.** Die Promotion stützte sich auf «alle elf Server erfüllen den Check heute». Elf war eine **Stichprobe**; das Portfolio hat 43:

| | Anzahl |
|---|---|
| erfüllen den Check mit einer Politik | 22 |
| Wiederholungspfad vorhanden und verletzt | **6** |
| kein Wiederholungspfad — `pass` nach der neuen Regel | 15 |

Die sechs sind `amtsblatt-mcp`, `bag-health-mcp`, `openlex-mcp`, `swiss-environment-mcp`, `swiss-statistics-mcp`, `zurich-opendata-mcp`. Die Stufe bleibt `enforced` und stützt sich damit nach §2.3 Schritt 3 auf «**Rückstand bewusst akzeptiert**» statt auf «die betroffenen Server haben nachgezogen» — sechs benannte Server mit je derselben, dreizeiligen Behebung, jeder Befund von Hand am Quelltext bestätigt. Ein Satz, der weiter «alle erfüllen ihn» behauptet hätte, wäre der Fehler aus `OPS-004` gewesen.

**Gegen Drift gepinnt.** Die Regel entscheidet über 15 Server und wurde von nichts erzwungen — dieselbe Ausgangslage wie beim Advisory-Satz, der beim ersten Anlass driftete. `tests/test_catalog_criteria.py` hält jetzt drei Eigenschaften fest: dass der Abschnitt existiert, dass die Pass Criteria ihre Voraussetzung nennen, und dass das Transport-Kriterium seinen Zusatz «auch ohne eigene Schleife» behält.

**Gegenprobe geführt**, drei Mutationen, jede schlägt an ihrem eigenen Test an: Abschnitt entfernt · konditionalen Vorsatz gestrichen · Transport-Kriterium auf den alten Wortlaut zurückgedreht.

### Hinzugefügt — `OPS-010`: die Gegenprobe wird ein Abnahmekriterium, nicht eine Gewohnheit

**Ein neuer Check** (`OPS-010`, `high`, **`advisory`**, `applies_when: always`) — der Katalog wächst von 119 auf **120 in zwölf Kategorien**, 25 davon `advisory`.

Ein Test, der grün bleibt, wenn man die Implementierung entfernt, prüft nichts. Er kostet Laufzeit, erzeugt eine Zeile im Report und eine Überzeugung, die durch nichts gedeckt ist.

**Der Katalog lebte das bereits, aber nur nebenbei.** **Einundzwanzig** Checks tragen eine Gegenproben-Zeile in ihren Pass Criteria — `ARCH-013`, `ARCH-015`–`ARCH-017`, `ARCH-020`, `DRIFT-003`, `FID-003`, `FID-004`, `FID-006`, `HITL-006`, `IDENT-002`, `IDENT-004`, `OPS-005`–`OPS-008`, `SCALE-007`, `SCALE-009`, `SEC-024`, `SEC-026`. Das ist gute Praxis in Einzelfällen und **kein** Abnahmekriterium: Ein Check ohne eigene Zeile bekommt keine, und für den Rest der Suite wird die Frage nie gestellt. Der Skill [`mcp-transport-hardening`](https://github.com/malkreide/mcp-transport-hardening-skill) führt sie als Regel 6; hier war sie eine Gewohnheit.

**Zwei Untervarianten stehen ausdrücklich im Check, weil eine allgemeine Regel sie nicht fängt.** In beiden Fällen *gibt* es eine Gegenprobe, und sie ist wirkungslos:

- **Die Fake-Uhr, die nur beim Schlafen vorrückt**, kann eine Zusicherung über **echte** Zeit nicht widerlegen: Der Code, der die Wanduhr ignoriert, schläft nicht, also vergeht keine Zeit, also besteht er. Genau dieser blinde Fleck liess den Budget-Defekt aus `ARCH-014` durch **sechs** Server reisen. Die Regel ist eng geschnitten — nur Zusicherungen über Wanduhrzeit brauchen echte Zeit; eine Suite, die überall echt schläft, wird abgeschaltet und prüft dann gar nichts.
- **Der globale Monkeypatch auf ein fremdes Modul** (`monkeypatch.setattr(modul.asyncio, "sleep", …)`) sieht lokal aus und wirkt prozessweit: `modul.asyncio` **ist** das stdlib-Modul. Fremde Tests, die `asyncio.sleep(0)` zum Taktgeben benutzen, messen ab da nichts mehr — so ist in `srgssr-mcp` eine Parallelitäts-Prüfung eingebrochen, ohne rot zu werden. Der Ausweg ist eine eigene Naht (`modul._sleep`) plus ein Test, der sie bewacht.

**§2.5 durchlaufen.** `DRIFT-003` prüft **eine** Fehlerklasse (Assertions, die der Degradationspfad erfüllt) — ein Sonderfall mit eigener, enger Antwort. `OPS-008` sagt, wo Prüflogik **liegen** muss, damit sie mutationstestbar ist; dieser Check sagt, dass die Mutation dann auch stattfindet. `OPS-005` prüft, ob ein Gate **läuft**; dieser, ob es **scheitern kann** — ein Gate, das läuft und nicht scheitern kann, ist in `OPS-005` grün.

**Adoptionsstufe `advisory` nach §2.3.** Von 42 Portfolio-Repos mit Test-Verzeichnis zeigen **9** überhaupt eine Spur einer Gegenprobe, und **11** patchen das `asyncio` eines fremden Moduls prozessweit. Dazu kommt der ehrlichere Grund: Es ist der Check mit dem grössten Ermessensanteil — «zentrale Zusicherung» ist nicht greppbar —, und der Durchlauf muss erst sagen, ob das Kriterium überhaupt auditierbar ist, bevor es blockieren darf.

**Re-Audit-Auslöser nach §5: feuert nicht.** Punkt 4 — neuer Check, neuer Vertrag. Die einundzwanzig Checks mit eigener Gegenproben-Zeile bleiben unverändert; keiner verliert oder gewinnt ein Kriterium.

**Gegenprobe geführt**, drei Mutationen: `adoption: enforced` (5 Tests fallen), Check-Datei entfernt (24 fallen), `OPS-010` aus dem Advisory-Satz beider READMEs gestrichen (2 fallen).

### Hinzugefügt — `OPS-009`: die Fixture braucht eine Herkunft

**Ein neuer Check** (`OPS-009`, `high`, **`advisory`**, `tools_make_external_requests == true`) — der Katalog wächst von 118 auf **119 in zwölf Kategorien**, 24 davon `advisory`.

Ein handgeschriebener Mock kodiert die Annahme seines Autors und kann sie deshalb **prinzipiell** nicht widerlegen: Produktivcode und Fixture stammen aus demselben Kopf, zur selben Stunde, aus derselben Lektüre der Dokumentation. Wo beide irren, irren beide gleich — und die Suite bleibt dauerhaft grün.

**Der Katalog kannte die Folge viermal und die Ursache nie:**

| Check | Was der Mock nicht bemerken konnte |
|---|---|
| `DRIFT-004` | dass der Endpoint verschwunden ist |
| `FID-006` | dass die Felder eine Ebene tiefer liegen |
| `DRIFT-007` | dass die Kopfzeile ihre Schreibweise gewechselt hat |
| `FID-007` | dass eine Zählspalte `1 bis 5` enthält |

Vier Checks, vier Fundstücke, **eine** Ursache. Jeder sagt «gegen die echte Antwort prüfen», keiner sagt, woher die Antwort kommt, die im Repo liegt. Der Skill [`mcp-data-fidelity`](https://github.com/malkreide/mcp-data-fidelity-skill) nennt die Regel zweimal; der Katalog nirgends.

**Was der Check verlangt und was nicht.** Er verlangt **nicht**, dass Unit-Tests live gehen — `OPS-001` trennt Unit und Live aus guten Gründen. Er verlangt, dass die Fixture einmal von der **Quelle** kam und dass im Repo steht, **wann**. Ohne Datum ist «aufgezeichnet» nach zwei Jahren von «ausgedacht» nicht mehr zu unterscheiden: Die Datei sieht gleich aus.

**§2.5 durchlaufen.** `OPS-001` regelt die **Struktur** der Testlandschaft und sagt ausdrücklich «Unit-Tests verwenden `respx`» — und schweigt darüber, womit `respx` antwortet. `DRIFT-004` verlangt Live-Verifikation der **Endpoint-Konstanten**; ein Server kann ihn erfüllen und trotzdem hundert Unit-Tests gegen einen nie verglichenen Handmock fahren. Eigene Dimension: **die Herkunft der Testdaten**, nicht die Struktur der Suite und nicht die Adresse der Quelle.

**Adoptionsstufe `advisory` nach §2.3, und hier ist die Lücke am grössten.** Über 43 Portfolio-Repos haben **41 kein Fixture-Verzeichnis** und **keines** ein Aufnahmedatum. `enforced` am Merge-Tag wäre ein zu 100 % rotes Portfolio — der buchstäblichste Fall der Form, gegen die §2.3 existiert.

**Re-Audit-Auslöser nach §5: feuert nicht.** Punkt 4 — neuer Check, neuer Vertrag. `OPS-001` und `DRIFT-004` bleiben unverändert.

**Gegenprobe geführt**, drei Mutationen: `adoption: enforced` (5 Tests fallen), Check-Datei entfernt (24 fallen), `OPS-009` aus dem Advisory-Satz beider READMEs gestrichen (2 fallen).

### Hinzugefügt — `FID-007`: eine Zahlenspalte, die keine Zahlen enthält

**Ein neuer Check** (`FID-007`, `high`, **`advisory`**, `tools_make_external_requests == true`) — der Katalog wächst von 117 auf **118 in zwölf Kategorien**, 23 davon `advisory`.

Amtliche Quellen unterdrücken kleine Fallzahlen und schreiben statt der Zahl `1 bis 5`, `<5`, `NULL`, `k.A.` oder gar nichts. Die Spalte heisst weiterhin «Anzahl» — ein Teil ihrer Zellen ist keine Zahl.

**Drei Verhaltensweisen, drei Bewertungen, und die mittlere ist der Gegenstand:**

| Verhalten | Bewertung |
|---|---|
| Absturz | **laut und schlecht** — der Nutzende sieht «unerwarteter interner Fehler» |
| als `0` zählen | **still und schlimmer** — die Summe bleibt plausibel, ist zu tief, und durch nichts als falsch erkennbar |
| ausnehmen **und** kennzeichnen | **richtig** |

**Der Befund** (`zh-education-mcp` / BISTA, 2026-08-03): **18.6 %** der Sek-I-Zeilen und **18.1 %** der Staatsangehörigkeits-Zeilen tragen `1 bis 5` statt einer Zahl. Fast jede fünfte Zeile — kein Randfall.

**Die Kennzeichnung ist der Check, nicht das Ausnehmen.** Wer die Zeile stillschweigend überspringt, liefert dieselbe zu tiefe Zahl wie der, der `0` zählt, nur ohne den Umweg. Der Check verlangt deshalb, dass das **Tool-Result** die Zahl der ausgenommenen Zeilen nennt und die Richtung der Abweichung benennt («die echten Werte liegen höher»). Das Modus-2-Testmuster stellt beide Varianten nebeneinander und zeigt, dass sie **dieselbe Zahl** liefern — was sie unterscheidet, ist ausschliesslich der Hinweis.

**§2.5 durchlaufen.** Der Check schliesst eine Lücke zwischen zwei bestehenden: `FID-003` behandelt die **Leermenge** (es kam nichts), `DRIFT-002` den **Fallback** (es kam ein anderer Datensatz). Hier kommt der richtige Datensatz, vollständig, und ein Fünftel seiner Zellen trägt keinen addierbaren Wert. `FID-006` prüft, ob das Feld am erwarteten **Ort** liegt — hier liegt es dort und trägt etwas anderes, als sein Name verspricht. Eigene Dimension: **die Klasse des Werts**, nicht seine Anwesenheit und nicht seine Lage.

**Adoptionsstufe `advisory` nach §2.3.** Über 43 Portfolio-Repos kennt **genau einer** die Unterdrückungsmarker — `zh-education-mcp`, nach dem Vorfall. `enforced` auf `high` am Merge-Tag träfe jeden Server, der irgendetwas summiert. Der Check ist über `applies_when` breit und in der Sache schmal; nur ein Durchlauf kann die beiden auseinanderhalten.

**Re-Audit-Auslöser nach §5: feuert nicht.** Punkt 4 — neuer Check, neuer Vertrag. `FID-003`, `FID-006` und `DRIFT-002` bleiben unverändert.

**Gegenprobe geführt**, drei Mutationen: `adoption: enforced` (5 Tests fallen), Check-Datei entfernt (24 fallen), `FID-007` aus dem Advisory-Satz beider READMEs gestrichen (2 fallen).

### Hinzugefügt — `DRIFT-007`: die Schreibweise eines Feldnamens ist Teil des Vertrags

**Ein neuer Check** (`DRIFT-007`, `high`, **`advisory`**, `tools_make_external_requests == true`) — der Katalog wächst von 116 auf **117 in zwölf Kategorien**, 22 davon `advisory`.

**Der Befund** (`zh-education-mcp` / BISTA, 2026-08-03): Eine Quelle wechselte die Schreibweise ihrer CSV-Kopfzeile von `Schulgemeinde` auf `schulgemeinde`. Der Code hatte die Grossschreibung fest verdrahtet, fand danach nichts mehr und meldete «nicht gefunden» — vier von sechs Datensätzen, acht Tools, **alle Unit-Tests grün**. Ein Ausfall, der wie eine Antwort aussieht.

Und die Schreibweise ist nicht einmal einheitlich: Am selben Tag lieferten vier der sechs genutzten Endpunkte derselben Quelle klein, zwei gross, und zwei mischten **innerhalb einer einzigen Kopfzeile**. Das ist der Grund, warum «auf die neue Schreibweise umstellen» keine Behebung ist — es ist dieselbe feste Verdrahtung in die andere Richtung.

**§2.5 durchlaufen, und Frage 2 war hier die schwierige.**

1. *Gibt es den Check schon?* Nein. Kein Check nannte Feldnamen. `DRIFT-004` prüft Endpoint-**Konstanten** live — eine Ebene darüber: Ein Endpoint kann erreichbar und richtig sein und trotzdem andere Feldnamen liefern als gestern.
2. *Prüft ein vorhandener Check die richtige Sache am falschen Umfang?* `FID-006` ist der ernsthafte Kandidat, und er ist näher dran, als die Suche nach «Feldname» zeigt: Sein Kriterium «die vom Code **gelesenen** Felder werden auf dem ersten Eintrag bestätigt» plus «mindestens ein Test gegen die **echte** Antwort» **fängt den Belegfall**. Trotzdem ein eigener Check, weil die **Behebung** eine andere ist. `FID-006` sorgt dafür, dass der Ausfall auffällt; auf einer Quelle, die pro Endpunkt anders schreibt, ist strenge Bestätigung aber die falsche Antwort — sie ergäbe sechs korrekte Prüfungen, die beim nächsten Wechsel genauso laut scheitern wie vorher leise. Die Normalisierung an der Parse-Grenze verhindert den Ausfall, statt ihn zu melden. Sie in `FID-006` aufzunehmen hiesse, dessen Pass-Criteria ein `oder` zu geben, das mit «Struktur bestätigen, bevor gezählt wird» nichts zu tun hat — genau das Signal, das §2.5 als Grenze zum neuen Check nennt.
3. *Eigene Dimension?* Ja: **Unempfindlichkeit gegen eine Vertragsänderung**, nicht ihre Entdeckung. Die Abgrenzung zu `FID-006`, `DRIFT-004` und `IDENT-001` steht als eigener Absatz im Check, damit ein Server für eine Ursache nicht zwei Findings erzeugt.

**Adoptionsstufe `advisory` nach §2.3, und der Durchlauf steht dahinter.** Über 43 Portfolio-Repos lesen **acht** CSV; **sieben davon** verdrahten die Schreibweise der Kopfzeile fest, genau einer normalisiert sie (`zh-education-mcp`, nach dem Vorfall). `enforced` auf `high` am Merge-Tag hiesse sieben von acht rot für eine Eigenschaft, nach der nie jemand gefragt hat — die Form, gegen die §2.3 existiert. Er verlässt `advisory` nach dem Durchlauf, der zeigt, wie oft Pass-Weg B (bestätigen statt normalisieren) die ehrliche Antwort ist und wie oft die Ausrede.

**Re-Audit-Auslöser nach §5: feuert nicht.** Punkt 4, nicht Punkt 5 — «ein neuer Check ist ein neuer Vertrag». Die vier Fälle a–d setzen alle eine Änderung an einem **bestehenden** Check voraus; `FID-006` bleibt unverändert.

**Gegenprobe geführt**, drei Mutationen, jede schlägt an: `adoption: enforced` statt `advisory` (5 Tests fallen), Check-Datei entfernt (24 Tests fallen), `DRIFT-007` aus dem Advisory-Satz beider READMEs gestrichen (2 Tests fallen).

### Geändert — Die Kettentabelle nannte den Transport-Skill zwei Releases zu alt

`SKILL.md` führte [`mcp-transport-hardening-skill`](https://github.com/malkreide/mcp-transport-hardening-skill) als «v2.0.0, zwölf Regeln». Dort steht inzwischen **v2.2.0 mit dreizehn**: Regel 13 («Ein Guard prüft nicht, was vor ihm abgezweigt wurde») ist dazugekommen, und drei bestehende Regeln haben gelernt.

**Dieselbe Klasse wie die Repo-Description, eine Ebene weiter aussen.** Der `repo-description`-Guard prüft eine Behauptung, die ausserhalb des Repos, aber innerhalb der eigenen Reichweite steht — die Description gehört diesem Repo. Diese hier gehört einem **fremden** Repo: Kein Check hier kann sie lesen, und drüben weiss niemand, dass es sie gibt. Sie altert deshalb geräuschlos und sieht dabei weiterhin wie eine gepflegte Angabe aus. Ein Guard dafür wäre möglich (Tag-Liste des Nachbarn abrufen), aber er hätte dieselbe Eigenschaft wie der Description-Guard: Er kann nur melden, nicht beheben — hier ist die Behebung immerhin ein Commit.

**Die Lücken-Zeile lernt Regel 13 mit.** Bisher: «seine Regeln 2, 6 und 7 hat der Katalog nicht, Regel 5 nur teilweise (`DRIFT-003`)». Neu auch Regel 13 als teilweise gedeckt — [`OPS-005`](./checks/OPS-005.md) führt ausdrücklich den Guard, der nie gegen `main` gelaufen ist, aber nicht den Zweig, der vor dem Merge geschnitten wurde und ihn deshalb nie ausführt. Eine Hälfte, nicht die Regel.

**Nicht geändert:** die Zeilen 333 in beiden READMEs. Sie sagen «seit seiner v2.0.0 zusätzlich `ARCH-015`–…» und benennen damit den Zeitpunkt, an dem diese Checks zum Gegenstand wurden — eine historische Angabe, die durch ein neueres Release nicht falsch wird. Auch die Check-Liste selbst bleibt: Von den vier seit dieser Zuordnung hinzugekommenen Checks trifft keiner eine Transport-Regel, `SEC-028` eingeschlossen (er gehört zur ausgehenden Richtung, die jener Skill ausdrücklich abgrenzt).


---

## [v2.2.0] — 2026-08-07 — Plausibel, und über die falsche Sache

**Ein neuer Check** (`SEC-028`, `high`, `enforced`) — der Katalog wächst von 115 auf **116 in zwölf Kategorien**, 21 davon `advisory`, 1205 Tests. Dazu ein Fix am Ziel-Anker, gefunden auf einer fremden Maschine statt in der CI.

**Die Klammer über beide Punkte:** ein Wert, der richtig aussieht und etwas anderes benennt, als er behauptet. `_resolve_and_validate` wirft `PermissionError` und meldet «Egress-Policy» — auch dann, wenn nur der Resolver gezuckt hat. `target_revision()` liefert vierzig Hexziffern, plausibel, und über ein anderes Repository. In beiden Fällen ist nichts leer, nichts wirft, nichts wird rot; falsch ist allein, worauf der Wert zeigt. Und beide Male ist der Schaden nicht das Falsche selbst, sondern dass es woanders hinführt: einmal in eine Konfiguration, in der nichts zu finden ist, einmal in einen Audit-Trail, der einen fremden Baum bezeugt.

**Einstufung `minor`.** Der neue Check erweitert, ohne Reichweiten bestehender Checks oder Profil-Felder zu ändern — `applies_when` ist wörtlich das von `SEC-005` und `ARCH-014`, das Profil-Schema bleibt unberührt. Der Anker-Fix ist eine Korrektur am Werkzeug, kein Katalogeingriff.

### Re-Audit-Auslöser nach §5: keiner feuert — und das ist geprüft, nicht geschwiegen

| Eintrag | §5-Prüfung | Ergebnis |
|---|---|---|
| `SEC-028` (`high`, `enforced`, neu) | Punkt **4**, nicht Punkt 5: «Ein neuer Check ist ein neuer Vertrag. Bestehende Audits sind nicht rückwirkend ungültig.» Die vier Fälle a–d setzen sämtlich eine Änderung an einem **bestehenden** Check voraus — Severity (a), Reichweite (b), Kriterium (c), Adoptionsstufe (d). Keiner trifft zu, weil es vorher nichts gab, das sich hätte ändern können. | **feuert nicht** |
| Ziel-Anker (`target_revision()`) | §5 regelt Änderungen am **Katalog**, nicht am Werkzeug. Keine Severity, keine Reichweite, kein Prüfkriterium hat sich bewegt. | **feuert nicht** — aber siehe unten |

**Der Anker-Fix hat trotzdem eine Folge für alte Läufe, und sie ist keine §5-Folge.** Ein Lauf, dessen `--target-repo` auf ein Verzeichnis *unterhalb* einer Repo-Wurzel zeigte, nennt in `audit-meta.json` eine SHA aus dem umgebenden Baum. Das macht sein Ergebnis nicht falsch — es macht seinen **Anker** wertlos, und die beiden sind nicht dasselbe. Nachprüfbar mit `git -C <target_repo> rev-parse --show-toplevel`: Kommt ein anderer Pfad zurück als `target_repo`, belegt jener Lauf nicht, was sein Report behauptet. Das gehört in den CHANGELOG und nicht in die Warteschlange — dieselbe Unterscheidung, die §5 bei den Gegenrichtungen von b) und d) trifft.

[`docs/re-audit-queue.md`](docs/re-audit-queue.md) trägt dieses Release deshalb mit einem **leeren** Auslöser-Block. Ein Release, das dort gar nicht auftaucht, wäre von einem Release ohne §5-Prüfung nicht zu unterscheiden — genau der Unterschied, den §2.6 eine Ebene höher meint. Die Auslöser aus `v2.1.0` und `v2.0.0` bleiben darunter stehen; sie sind nicht dadurch erledigt, dass ein neues Release erschienen ist.

### Hinzugefügt — `SEC-028`: der Egress-Guard muss sagen können, warum er abgewiesen hat

**Ein neuer Check** (`SEC-028`, `high`, `enforced`, `tools_make_external_requests == true`) — der Katalog wächst von 115 auf **116 in zwölf Kategorien**.

`SEC-004` fragt, ob die aufgelöste IP erlaubt ist. `SEC-005` fragt, ob sie auch die benutzte ist. Der neue Check fragt das Dritte: Verlassen die beiden Lagen, an denen ein Egress-Guard scheitert, ihn **unterscheidbar**?

| Lage | Eigenschaft | Richtige Behandlung |
|---|---|---|
| Host löst auf interne/nicht-routbare Adresse auf | deterministisch | kein Retry, Meldung nennt die Policy |
| Die Auflösung selbst scheitert (`gaierror`, Resolver-Timeout) | transient | Retry, Meldung nennt die Policy **nicht** |

**Der Befund** (`zh-education-mcp`, `src/zh_education_mcp/http_client.py`, 2026-08-03): `_resolve_and_validate(host)` wirft `PermissionError` in beiden Zweigen. Daraus zwei Schäden mit einer Ursache — die Retry-Schleife überspringt `PermissionError` bewusst und wiederholt damit auch das DNS-Zucken nicht (beobachtet: drei aufeinanderfolgende Tool-Aufrufe scheiterten, der vierte ging durch), und beide Lagen melden «Ausgehende Anfrage durch Egress-Policy blockiert», was Nutzende bei einem Auflösungsfehler in eine Konfiguration schickt, in der nichts zu finden ist.

**Warum `SEC` und nicht `OBS`, und warum `high`.** Der zweite Schaden hat eine Sicherheitsrichtung: Wer die Meldung dreimal sieht und dreimal ein DNS-Zucken vorfindet, lernt sie als Rauschen — und der vierte Fall ist der echte Policy-Verstoss. Eine Kontrolle, die von einer Störung nicht zu unterscheiden ist, wird wie eine Störung behandelt.

**§2.5 durchlaufen, alle drei Fragen, bevor die Datei entstand:**

1. *Gibt es den Check schon und `applies_when` schliesst den Fall aus?* Nein. `ARCH-014` (Retry-Politik) hat wörtlich dieselbe Klausel und greift bei genau diesen Servern.
2. *Prüft ein vorhandener Check die richtige Sache am falschen Umfang?* Das war der ernsthafte Kandidat, und die Antwort ist nein. `ARCH-014` prüft die **Entscheidung** der Retry-Politik — was wiederholt wird, wie schnell, wie lange. Gemessen an dem, was sie sehen kann, ist die Politik im Befund **korrekt**: Sie überspringt einen Typ, der laut Namen ein Policy-Verstoss ist. Die Verification von `ARCH-014` zu erweitern hiesse, sie über die Herkunft der Exception urteilen zu lassen, die sie fängt — ein anderer Gegenstand, und es würde ein `oder` in die Pass-Criteria zwingen, das mit «begrenzt, gestreut, gehorsam» nichts zu tun hat. Genau das Signal, das §2.5 als Grenze zum neuen Check nennt.
3. *Eigene Dimension?* Ja: **Unterscheidbarkeit am Werfort.** `ARCH-014` prüft die Entscheidung, `OBS-001` den Kanal (beide Lagen sind Execution Errors und liegen auf demselben — OBS-001 ist erfüllt und die Verwechslung trotzdem da), `OBS-007` die Nachvollziehbarkeit (ein Log ist für Menschen nach dem Vorfall, ein Diskriminator für Code während des Vorfalls). Die Abgrenzung zu allen dreien steht als Tabelle im Check, damit ein Server für eine Ursache nicht mehrere Findings erzeugt — der Fehler, den `SEC-004`/`SEC-005` bis v1.3.1 hatten.

**Adoptionsstufe `enforced`, und was daran ungemessen ist.** Die Reichweite ist wörtlich die von `SEC-005`, also dieselbe Servermenge, für die `SEC-005` die Stufe bereits mit einer Tabelle begründet hat; der Aufwand hier ist kleiner (`S` — zwei Exception-Klassen, ein Zweig, eine Meldungsabbildung, zwei Tests). **Ungemessen ist, wie viele davon heute bestehen.** Die Vermutung — wenige, weil ein einziger `PermissionError` die naheliegende Art ist, einen Guard zu schreiben — steht im Check als Vermutung und nicht als Zahl, weil ein Portfolio-Durchlauf sie in einer Stunde ersetzen kann. Was die Stufe umkehren würde und welche drei Stellen dann zu ändern sind, steht ebenfalls dort.

**Kein Re-Audit-Auslöser.** Punkt 4 der Katalog-Versionierung ist eindeutig: Ein neuer Check macht bestehende Audits nicht rückwirkend ungültig. Die vier Fälle unter Punkt 5 (a–d) setzen sämtlich eine Änderung an einem **bestehenden** Check voraus; keiner trifft zu. `docs/re-audit-queue.md` bleibt unberührt.

**Der Description-Guard wird rot, bis die Repo-Description die neue Zahl nennt.** Sie liegt ausserhalb des Repos, also korrigiert sie kein Commit — `python tools/check_repo_description.py --repo malkreide/mcp-audit-skill` gibt den fertigen Text aus. Das ist der Guard, der genau dafür gebaut wurde, und er tut hier zum ersten Mal seit seinem Merge, wofür er da ist.

### Behoben — Der Ziel-Anker nannte die Revision eines fremden Repositorys

`target_revision()` prüfte nie, ob das Verzeichnis, das es bekommt, **selbst** ein Repository ist. `git -C <ordner> rev-parse HEAD` sucht aufwärts, bis es ein `.git` findet — also liefert jeder Ordner eine SHA, sobald irgendein Vorfahre ein Repository ist. In `audit-meta.json` stand dann `target_repo` mit dem einen Baum und `target_sha` mit einem Commit aus einem anderen. Vierzig Hexziffern, plausibel, und über das falsche Repo.

Das ist genau die Behauptung, gegen die der Anker in `v1.7.0` gebaut wurde. Er hielt fest, *woran* ein Lauf hängt — und konnte still an etwas anderem hängen, als er nannte.

**Gefunden auf einer fremden Maschine, nicht in der CI.** Der Wächter dafür existierte («ein Nicht-Repo ist ein Fehler, keine leere SHA»), war aber nur zufällig grün: Auf den Runnern liegt das Temp-Verzeichnis unter keinem Repository, also scheiterte `rev-parse` dort ohnehin. Rot wurde der Test erst auf einem Rechner, dessen **Home-Verzeichnis** ein Git-Repository ist — damit hat jeder temporäre Pfad einen Vorfahren. Der Test prüfte also nicht die genannte Eigenschaft, sondern eine Eigenschaft der Umgebung.

Behoben durch drei Zeilen vor dem `rev-parse HEAD`: `--show-toplevel` holen und gegen den übergebenen Pfad vergleichen. Das Ziel muss die **Wurzel** eines Repositorys sein; ein Unterverzeichnis ist ab jetzt ein Fehler mit benanntem Fundort («git resolved it to …») statt einer stillen Fremd-SHA. Die milde Variante — Unterverzeichnis erlauben und `target_repo` auf die gefundene Wurzel korrigieren — wurde verworfen: `--target-repo` benennt das auditierte Repo, und ein Zeiger auf `src/` ist eher ein Vertipper als eine Absicht.

Der neue Test baut den Vorfahren-Fall **absichtlich** auf, statt sich darauf zu verlassen, dass es ihn nicht gibt. Die Gegenprobe zeigt alle drei Zustände, und die dritte Zeile ist der Grund für den Test:

| Lauf | Ergebnis |
|---|---|
| mit Fix, Temp unter einem Repo | grün |
| ohne Fix, Temp unter einem Repo | beide Tests rot — der gemeldete Fehler, reproduziert |
| ohne Fix, gewöhnliches Temp (= CI) | **nur der neue Test rot**, der alte grün |

**Für bestehende Audit-Läufe:** Betroffen ist nur, wessen `--target-repo` auf ein Verzeichnis zeigte, das keine Repo-Wurzel ist — dann nennt `audit-meta.json` eine SHA aus dem umgebenden Baum. Nachprüfbar mit `git -C <target_repo> rev-parse --show-toplevel`: Kommt ein anderer Pfad zurück als `target_repo`, ist der Anker jenes Laufs wertlos. Kein §5-Fall — §5 regelt Änderungen am Katalog, nicht am Werkzeug —, aber ein Lauf mit falschem Anker belegt nicht, was sein Report behauptet.

---

## [v2.1.0] — 2026-08-07 — Der Katalog misst, was passiert, statt zu lesen, wie es aussieht

**Drei neue Checks** (`OBS-008`, `ARCH-022`, `FID-006`, alle `advisory`) — der Katalog wächst von 112 auf **115 in zwölf Kategorien**, 21 davon `advisory`, 1199 Tests. Dazu geschärfte Verifikation an `DEP-001`, `ARCH-003`, `ARCH-020`, `FID-003` und `IDENT-002`, eine neue Doku-Seite, und zwei Nachträge aus dem Werkzeug darunter.

**Die Klammer über fast alle Punkte** steht in der neuen `docs/semantik-statt-gestalt.md`: Ein Check greift semantisch, nicht über die Form. Die Runde liefert dazu vier Belege, und alle vier ersetzen ein Lesen durch ein Ausführen — `DEP-001` **löst auf**, `ARCH-022` **importiert**, `OBS-008` **startet**, `ARCH-003` **zählt Requests**. Wo vorher ein Muster im Quelltext genügte, muss jetzt etwas laufen und ein Ergebnis liefern.

### Re-Audit-Auslöser nach §5: einer feuert, einer wartet — beide `§5c`

Die meisten Änderungen dieser Runde haben ihre Nicht-Auslösung selbst geprüft und im jeweiligen Eintrag festgehalten: `ARCH-003` und `ARCH-020` sind `medium`, die drei neuen Checks sind `advisory`, und Punkt 5 greift erst ab `high`. Zwei Einträge haben die Frage gar nicht gestellt — `DEP-001` und `FID-003`, beide `high` und beide `enforced`. Nachgeholt:

| Check | Warum §5c | Reichweite | Status |
|---|---|---|---|
| `DEP-001` (`high`, `always`) | Der Check verlangte eine Obergrenze und liess offen, **welche**. Ein `pass` von vorher belegt, dass ein Deckel dasteht — nicht, dass er die richtige Grenze zieht (Modus 4a), und nicht, dass er überhaupt etwas tut (Modus 4b). Beides war nie gemessen. | `always` → **39 abgeschlossene Audits** | **feuert jetzt** |
| `FID-003` (`high`) | Der dritte Ausgang — die Rückfrage — ist neu Pass-Kriterium. Ein Server, der `input_required` mit der Leermenge vermischt, hat vorher bestanden, weil niemand danach gefragt hat. | `tools_make_external_requests == true` **und** Baseline `2026-07-28` | **feuert noch nicht** — gemessen am 2026-08-07 steht **kein einziger** der 42 Server auf `2026-07-28`; der Auslöser greift pro Server bei seiner Migration |

**Der Portfolio-Sweep vom 2026-08-02 zählt nicht als Erledigung.** 28 Befunde über 24 Server, gedeckelte Abhängigkeiten 61 → 89 — aber gelaufen ist er gegen das alte Kriterium, *Deckel vorhanden*, nicht gegen das neue. Ein Repo, das in diesem Sweep sauber wurde, hat damit einen Deckel, dessen Grenze und Wirkung weiterhin ungemessen sind.

`FID-003` ist damit derselbe Fall wie §5e in `v2.0.0`: ein Auslöser mit benanntem, aber noch nicht eingetretenem Ereignis. Er steht in der Warteschlange als *wartend* und nicht als *erledigt* — das ist der Unterschied, den §2.6 eine Ebene höher meint.

Die Server-Liste steht in [`docs/re-audit-queue.md`](docs/re-audit-queue.md), auf den Stand dieses Release gebracht, mit der Herkunft jeder Zahl.

### Geändert — §0.5 kennt jetzt den zweiten Fall, und `ruff.toml` beantwortet die offene Frage

Zwei Nachträge aus PR #101, beide gemessen statt vermutet.

**§0.5 hatte eine Lücke, die der eigene Rückvergleich gefunden hat.** Der Body von PR #101 enthielt keine spitzen Klammern — nur die zitierten `grep`-Aufrufe samt Anführungszeichen. Gespeichert stand dort `&#34;`, und weil das Zitat in Backticks steht, wird die Entität wörtlich angezeigt statt aufgelöst: aus einem kopierbaren Befehl wird einer, der nicht läuft. Kein Verlust wie bei `<ID>`, aber derselbe stille Mechanismus und dieselbe Ursachenlage wie beim bereits beschriebenen `&#39;`.

Bemerkenswert ist weniger das Zeichen als der Weg dorthin: Erwartet wurden die Klammern, angeschlagen hat etwas, an das niemand gedacht hatte. Die Regel in §0.5 zieht daraus die Konsequenz — Befehlszeilen in Agenten-Texten kommen ohne Anführungszeichen aus, und **auf eine Liste verdächtiger Zeichen ist kein Verlass**, die ist immer eine Zeichenklasse zu kurz. Der Rückvergleich bleibt der einzige Beleg. Anti-Pattern 11 mitgezogen.

**Und die Frage, die der `line-length`-Kommentar offen liess.** Er beschrieb, dass ein Eintrag keine Kopiertauglichkeit herstellt, sagte aber nicht, ob dieses Repo überhaupt etwas exportiert. Nachgemessen, aus zwei unabhängigen Richtungen: Jeder dokumentierte Aufruf lautet `python "$SKILL_BASE/tools/…"` — die Werkzeuge laufen im Skill-Klon und werden nicht ins Zielrepo kopiert; und kein Pfad schreibt eine `.py` nach draussen, der einzige `shutil.copy` im Repo überträgt Finding-*Markdown* innerhalb eines Audit-Baums.

Exportiert werden `templates/audit-report.md` und `templates/finding.md` — Markdown, das kein Formatter anfasst. Ein Schritt, der `tools/` gegen 88/100/110/120 prüft, hätte damit **keinen Gegenstand**, und ein Gate, das nicht auslösen *kann*, ist genau die Dekoration, vor der `OPS-005` warnt. Die Abwesenheit steht jetzt als Entscheidung in `ruff.toml`, samt der Bedingung, unter der sie fällt: ein `scripts/`-Verzeichnis oder eine `.py`, die von hier aus kopiert wird.

Die Messtabelle im selben Kommentar ist als Momentaufnahme gekennzeichnet und nachgeführt — in vier Stunden ist der Baum von 58 auf 60 Dateien gewachsen, bei 100 von 42 auf 43 betroffene. Die Zahlen altern, die Richtung nicht.

### Neu — `OBS-008`: Der Server sagt an, dass er bedient (advisory, medium)

Ein MCP-Server auf stdio hat keinen Port, keinen Health-Endpunkt und keinen Exit-Code, solange er läuft. «Läuft» war damit keine Beobachtung, sondern eine Annahme — und der Katalog stellte dazu keine Frage.

**Die Erhebung (2026-08-03, 42 veröffentlichte Server):** gestartet mit geschlossenem stdin, sechs Sekunden Geduld. Ohne stdin gibt es keine Anfrage, also ist alles auf stderr Selbstauskunft. 27 Server melden sich, **13 schweigen ganz, 2 geben nur den FastMCP-Banner des SDK aus**. 15 von 42 sind von aussen nicht von einem Server zu unterscheiden, der beim Import gestorben ist.

**Was dabei durchrutscht:** `zh-education-mcp` `0.2.4` startete überhaupt nicht — der Prozess kam hoch, brach in der Initialisierung ab und beendete sich still. Weil er auch im Normalfall geschwiegen hätte, gab es keinen Unterschied zu bemerken; der Zustand blieb monatelang unentdeckt.

Die drei Marker-Regeln stammen sämtlich aus Messungen, nicht aus Geschmack:

- **Strukturiertes Log: Das `event`/`msg`-Feld wird EXAKT verglichen.** `openlex-mcp` war als «Lifespan gestartet» dokumentiert; das Feld lautete «Lifespan gestartet — geteilter HTTP-Client bereit». Ein Präfix-Vergleich hätte gepasst und wäre bei der nächsten Umformulierung gebrochen — einer Änderung, die niemand für eine Schnittstellenänderung hält. Erklärende Zusätze gehören in eigene Felder.
- **Klartext: eine stabile Teilzeichenkette genügt.** Ohne Feld gibt es nichts exakt zu vergleichen; das ist der Preis unstrukturierter Logs und kein Grund, Regel 1 aufzuweichen.
- **Nie ein Zeitstempel** — und nichts anderes Laufvariables (PID, Port, Dauer, konfigurationsabhängige Anzahlen). Passt beim ersten Lauf und nie wieder.

**Der SDK-Banner zählt nicht**, aus zwei Gründen: Er erscheint, sobald das Framework-Objekt läuft — also *bevor* der Lifespan Clients gebaut und Konfiguration validiert hat, er wäre bei `zh-education-mcp` erschienen —, und sein Wortlaut gehört dem SDK und ändert sich beim nächsten Update ohne Release des Servers. Dieselbe Mechanik wie in `DEP-001`, eine Ebene höher.

**Advisory, mit der Zahl als Begründung:** 15 von 42 auf `fail` am Merge-Tag wäre ein rotes Portfolio für eine Eigenschaft, um die nie jemand gebeten hat — genau die Form, die `SKILL.md` §2.3 verhindern soll. Die offene Frage für den Übergang ist benannt: ob die Exakt-Regel auf dem `event`-Feld bei Servern, die einen Marker führen, Fehlalarme erzeugt.

Der Check verlangt zusätzlich die **negative Kontrolle**: Ein leeres stderr kann auch heissen, dass die Messung nichts gemessen hat. Ein erzwungener Fehlstart muss Ausgabe erzeugen, sonst ist «kein Marker» kein Ergebnis.

### Neu — `ARCH-022`: Die Versionsquelle importiert das Paket-Root nicht (advisory, medium)

`IDENT-002` sagt, **woher** die Version kommt. Offen blieb, **wo** sie steht und wer sie holen darf.

**Der Fall (`i14y-mcp`):** `client` braucht die Version für den User-Agent und liest sie aus dem Paket-Root; das Root importiert `server`, `server` importiert `client`. Der Import läuft im Kreis, und dass es trotzdem funktioniert, hängt an einer einzigen Eigenschaft — dass `__version__` **oberhalb** von `from .server import mcp` steht. Die Version aus einem halb initialisierten Root zu ziehen hält, bis jemand zwei Zeilen umsortiert. Und Importe nach oben zu sortieren ist genau die Änderung, die durch jedes Review geht. `bag-health-mcp` trägt dieselbe Form.

Die Lösung ist ein eigenes `_version.py` als **Blatt** im Importgraphen: Es importiert nichts aus dem eigenen Paket, also kann kein Pfad durch es zurückführen. Damit ist die Zeilenreihenfolge im Root wieder das, wonach sie aussieht — Formatierung.

**Die Doppelmessung ist Teil des Checks, nicht eine Empfehlung dazu.** Gemessen wird zweimal in je **frischem** Interpreter: KALT (Submodul zuerst) und WARM (Root zuerst). Nur der Vergleich trägt die Aussage — KALT rot / WARM grün ist ein echter Zyklus, beide rot ist ein kaputter Aufbau, beide grün ist kein Befund aus dieser Messung. Ein einzelner Interpreter, der beides nacheinander tut, misst die zweite Frage nicht mehr: Nach dem ersten Import steht das Paket in `sys.modules`.

**Warum das ausdrücklich dasteht:** Der `bag-health-mcp`-Befund wurde beim ersten Durchgang als Reihenfolge-Artefakt abgetan — auf Basis eines einzigen warmen Laufs, der erwartungsgemäss grün war. Das war falsch, und der kalte Lauf hat es gezeigt. Die Fehleinschätzung steht im Check, weil sie die Regel begründet.

Dazu der Pfad, der bei Nutzenden wirklich läuft: Ein Konsolen-Skript auf `pkg.server:main` importiert das Submodul — das ist der **kalte** Pfad, und er ist der, den Tests fast nie nehmen.

**Advisory**, hier aus dem umgekehrten Grund wie bei `OBS-008`: Der Check ist schmal, zwei Server sind bestätigt, und seine Beweismethode ist zweimal gelaufen. Das genügt für einen Befund und noch nicht dafür, ein Release zu blockieren.

### Geändert — `DEP-001` misst die Obergrenze, statt sie zu raten

Der Check verlangte eine Obergrenze und liess offen, **welche**. Die bequeme Antwort ist die nächste runde Zahl, und sie ist in beide Richtungen falsch: zu tief sperrt sie eine Major-Version aus, die längst läuft, zu hoch lässt sie genau die herein, die den Import bricht.

> Der Deckel wird gegen das gemessen, was heute nachweislich installiert **und importiert** wird.

`structlog>=24.1,<27` ist deshalb kein Tippfehler: `<27` steht dort, weil `26.1.0` belegt funktioniert — installiert, importiert, Suite gelaufen. Neuer **Modus 4a** hält das fest (höchste vom Cap erlaubte Version installieren, importieren, testen), und «als kompatibel dokumentiert» zählt dabei nicht als Messung.

Neuer **Modus 4b** beantwortet die zweite Frage, die bisher niemand stellte: *Tut der Deckel überhaupt etwas?* Eine Obergrenze, die ohnehin nie erreicht wird, ist Text ohne Wirkung und sieht im Diff genauso aus wie eine wirksame. Der Gegenversuch: **Cap entfernen, gegen den Index auflösen — der nächste Major muss hereinkommen.** Tut er das nicht, ist die Wirkung ungeprüft, und das steht so im Report statt als Pass.

Der Belegfall ist geschärft: `swiss-energy-mcp` `0.3.3` deklarierte `mcp` ohne Cap; `mcp` 2.0.0 entfernte `mcp.server.fastmcp`, jedes frische `pip install` löste auf die 2er-Linie auf, und das Konsolen-Skript starb mit `ModuleNotFoundError`. **Das Artefakt hat sich nicht geändert, die Antwort des Resolvers hat sich geändert.** Der Portfolio-Sweep vom **2026-08-02** zeigt, dass das kein Einzelfall in zwei Repos war: **28 Befunde über 24 Server**, alle behoben, gedeckelte Abhängigkeiten **61 → 89**.

### Geändert — `DEP-001` und `SDK-006` grenzen sich gegenseitig ausdrücklich ab

Beide Checks sehen dieselbe Zeile an, und die Verwechslung ist naheliegend genug, dass sie in **beiden** benannt gehört — statt einen dritten Check zu bauen, der dasselbe noch einmal fragt.

| | `SDK-006` | `DEP-001` |
|---|---|---|
| Frage | Ist die Migration 1.x → 2.x abgeschlossen? | Ist der Auflösungsraum jeder Abhängigkeit begrenzt? |
| Gegenstand | nur das Python-SDK `mcp` | jede Abhängigkeit der Distribution |
| Was ein Cap bedeutet | `<2` ist ein **Befund** | `<3` ist die **Erfüllung** |
| `applies_when` | `sdk_language == "Python"` | `always` |

In einem Satz: **`SDK-006` prüft, an welchem Major der Bound verankert ist. `DEP-001` prüft, dass es überhaupt einen zweiten Bound gibt.** `mcp>=1.28.1` verletzt beide — das ist ein Befund je Check, nicht ein doppelter. Ein makelloses `mcp>=2.0.0,<3` erfüllt `SDK-006` vollständig und sagt nichts über `httpx`, `pydantic` oder `structlog`. Beide Checks führen den Fehler «Befund unter dem anderen abgehakt» jetzt in ihren Common Failures.

### Geändert — `IDENT-002`: Ein Test mit Versions-Literal ist selbst eine Versions-Stelle

Wer die Versions-Stellen eines Servers zählt, zählt `pyproject.toml`, `server.json`, `__init__.py`, vielleicht ein `Dockerfile` — und hört bei den Dateien auf, die nach Konfiguration aussehen. `tests/` steht auf keiner dieser Listen.

**Der Fall (`hn-tech-signal-mcp`):** Der Release zog vier gezählte Stellen mit. Rot wurde die CI trotzdem, an `assert __version__ == "0.3.0"` in `tests/`. Das war die fünfte, und sie war nirgends erfasst.

**Die Behebung ist nicht, das Literal mitzuziehen.** Ein fünfter Ort in der Release-Checkliste macht die Liste länger und das Problem nicht kleiner; beim nächsten Mal ist es der sechste. Der Test muss auf die **Invariante** zeigen, die wirklich brechen kann — `__version__` gegen `server.json`, zwei unabhängig gepflegte Stellen. Der Unterschied ist nicht kosmetisch: Ein Literal-Vergleich bricht bei *jedem* Bump, also gerade dann, wenn alles richtig läuft; der Vergleich gegen `server.json` bricht nur, wenn zwei zusammengehörende Stellen auseinanderlaufen. Dass sie das tun, ist belegt — `IDENT-003` fand vier Server mit genau dieser Drift.

Ausdrücklich **nicht** die Behebung ist `assert __version__ == version("<dist-name>")`: Beide Seiten kommen aus denselben Metadaten, der Vergleich kann nicht widersprechen und ist grün, ohne etwas zu prüfen — dieselbe Falle, vor der der Abschnitt «Reichweite» desselben Checks bereits warnt.

Neu verlangt wird deshalb der Nachweis, dass der Test greift: **`server.json` verstimmen, Suite laufen lassen, Änderung zurücknehmen.** Ein Versions-Test, der nie rot war, ist von einem wirkungslosen nicht zu unterscheiden. Modus 1 sucht jetzt zusätzlich Versions-Literale unter `tests/`.

### Neu — `docs/semantik-statt-gestalt.md`: Checks greifen semantisch, nicht über die Form

Bewusst **kein** Check, und der Grund steht auf der Seite: Sie beschreibt keine Eigenschaft eines auditierten Servers, sondern eine unserer eigenen Prüfungen. Ein Check dafür hätte keinen Server, auf den er zeigen könnte.

**Der Vorfall:** Der erste Versions-Scanner in diesem Repo suchte Versionsnummern über ihre Gestalt (`\d+\.\d+\.\d+`) und hielt `127.0.0.1`, `10.0.0.0/8` und `0.0.0.0` für Versionsnummern. Alle passen auf das Muster, keiner ist eine Version.

Das ist schlimmer als ein fehlender Check: Rauschen wird pauschal weggeklickt, die Reaktion darauf ist Abschalten statt Nachschärfen, und ein Fehlalarm sieht aus wie ein Befund — wer ihn «behebt», ändert korrekten Code. Der Scanner hätte jemanden dazu gebracht, an einer Bind-Adresse zu drehen.

Die Seite gibt drei semantische Anker (Position, ausschliessender Kontext, Verhalten statt Text) und benennt den Preis, wenn es die nicht gibt: Die Ausgabe heisst dann **Kandidatenliste**, die Einordnung jedes Kandidaten ist Teil der Evidenz, und die negative Kontrolle gehört dazu. Die drei neuen bzw. erweiterten Checks dieser Runde sind Belege für den dritten Anker — `DEP-001` löst auf, `ARCH-022` importiert, `OBS-008` startet.

### Geändert — `ARCH-003` misst jetzt auch, was rausgegangen ist

Der Check prüfte, ob auf einer Leermenge ein Fuzzy- oder Vorschlagsmechanismus **existiert**. Beide Modi lasen dafür die **Antwort**: Empty-Result-Pattern im Quelltext, `match_type`-Feld, handlungsfähiger Hinweis. Keiner mass den **Request**. Ein Server, der seine eigenen Vorschläge still selbst absucht und deren Treffer unter `results` mischt, bestand ihn — die Antwort beantwortet dann einen Begriff, den der Aufrufer nie gewählt hat, und für das Modell ist eine so entstandene Zeile von einer echten nicht zu unterscheiden. `match_type: "fuzzy"` steht daneben, aber es sagt *dass* geraten wurde, nicht *welche Zeile zu welchem Begriff gehört*.

**Der Check hat es nicht nur übersehen, er hat es vorgeführt.** Das Pass-Pattern von Modus 1 legte `fuzzy[:10]` direkt unter `results` und holte seine Vorschläge über `popular_terms_starting_with(query[:3])` — ein fremdes Korpus-Vokabular statt einer Ableitung aus der Eingabe, also eine zweite Abfrage, die niemand angefordert hatte, dazu ein Präfix aus drei Zeichen, das den halben Bestand matcht. Der Remediation-Block zeigte dasselbe. Ein Pass-Pattern ist Kopiervorlage; was dort steht, wird gebaut. Beide Stellen sind korrigiert, und die Gegenrichtung hält jetzt ein katalogweiter Guard.

**§2.5 vor dem Vorschlag beantwortet, nicht danach:**

1. **`applies_when` zu eng?** Nein — `ARCH-003` gilt `always`.
2. **Richtige Sache am zu kleinen Umfang?** **Ja, hier liegt es.** Der Prüfgegenstand lag vollständig auf der Antwortseite.
3. **Eigene Prüfdimension?** Nein. Der Zähler wird in demselben Handgriff gesetzt wie der Mechanismus selbst — der Belegfall lieferte beides in *einem* Release —, und §2.5 verlangt, dass ein Check in **einem** Schritt behebbar bleibt. Das Gegensignal greift nicht: Die Erweiterung erzwingt kein `oder` in den Kriterien, das mit Kriterium 1 nichts zu tun hätte, sie schärft Kriterium 1.

Also Frage 2: Verification erweitern, **kein `FID-007`** — derselbe Ausgang wie bei `ARCH-020`, das den Pagination-Schnitt und die `ttlMs`-Ableitung aufgenommen hat, statt einen Check zu eröffnen. Der Vorschlag stand als [#102](https://github.com/malkreide/mcp-audit-skill/issues/102).

**Belegfall (Portfolio, 2026-08):** [`amtsblatt-mcp`](https://github.com/malkreide/amtsblatt-mcp), beide Hälften desselben Vorgangs. 0.20.0 lehnte Kriterium 1 ausdrücklich ab und begründete das mit Konkursmeldungen, Betreibungen, Erbschaftsaufrufen und Baueinsprachen — Rubriken, die die Allow-Liste des Servers gerade ausschliesst und die über kein Tool erreichbar sind. Die Ausnahme aus Kriterium 4 war damit für genau die Menge beansprucht, auf die Kriterium 1 anzuwenden gewesen wäre. Gefangen hat das erst das [Re-Audit vom 2026-07-30](https://github.com/malkreide/amtsblatt-mcp/blob/main/audits/2026-07-30T105205-Z-amtsblatt-mcp/findings/ARCH-003.md) — und zwar durch Lesen der Rubrik-Listen, nicht durch einen Modus dieses Checks. 0.22.0 hat es behoben.

**Neu: Modus 3 — Request-Zähler, Upstream gemockt.** Gezählt wird auf der Route: genau ein Request pro Aufruf, und sein Suchbegriff ist der des Aufrufers, unverändert. Dazu sechs Kriterien, alle aus dem Belegfall und dort je mit eigenem Test: Vorschläge aus der Eingabe abgeleitet statt aus einem Korpus geholt, zu kurze verworfen, heuristische Treffer in einem eigenen Feld mit dem erzeugenden Begriff, die Antwort sagt ausdrücklich, dass nicht verbreitert wurde — und die Gegenprobe nach §2.6, dass der Zähler einmal gegen eine Fassung gelaufen ist, die ihre Vorschläge absucht, und dort angeschlagen hat.

**Das Testpaar wird als Paar verlangt, und das ist die eigentliche Schärfung.** In `amtsblatt-mcp` existierte die Zähler-Hälfte **lange vor** dem Vorschlagsmechanismus: Der Server war nachweislich unschädlich und nachweislich nutzlos. Eine Hälfte allein liest sich wie Disziplin und ist keine — ein Check, der sie einzeln akzeptiert, prämiert genau den Zustand, den Kriterium 1 verbietet.

**Warum gemockt, obwohl `DRIFT-004` vor Mocks warnt.** Dort pinnt ein Mock eine Annahme über die Quelle. Hier ist der Prüfgegenstand das eigene Verhalten des Servers, und ein Live-Test kann es prinzipiell nicht sehen: Gegen die echte Quelle ist eine Suche mit einem Treffer von einer Suche mit einem still nachgereichten Ersatz-Begriff nicht zu unterscheiden. Der Zähler ist die einzige Stelle, an der die Unterscheidung existiert. Wo keine Route zählbar ist, ist der Ausgang `todo` — nach §2.6 hat ein Server, dessen Abfragen unbeobachtbar sind, den Modus verhindert, nicht bestanden.

**`evidence_required` von 2 auf 3.** Mit zwei Punkten blieb ein `pass` möglich, das die Request-Seite nie gesehen hat: Vorschlag da, `match_type` da, fertig. Der dritte Punkt ist der Zähler.

**Kein §5-Auslöser, und das ist keine Beruhigung.** Fall c) — Prüfkriterium korrigiert — trifft der Sache nach zu, greift aber nur bei `critical` und `high`; `ARCH-003` ist `medium`, `docs/re-audit-queue.md` bleibt unverändert. Trotzdem gilt: Ein `pass` aus der Zeit davor belegt über die Request-Seite **nichts**, weil sie niemand gemessen hat. Wer einen Server der letzten Durchläufe gegen den neuen Stand halten will, hat drei Assertions Arbeit, nicht ein Re-Audit.

`tests/test_arch_003_request_side.py` hält die Kriterien, das Paar und die Gegenprobe fest und scannt zusätzlich **alle** Checks darauf, dass keiner die Vermischung oder die Korpus-Vorschläge lehrt — entfernte Diff-Zeilen ausgenommen, die dürfen das Anti-Pattern zeigen. Jede Prüfung dort scheitert auch, wenn ihr Muster ins Leere greift; die Muster sind gegen die Fassung vor dieser Änderung gegengeprüft und schlagen dort an.

### Geändert — `line-length` steht jetzt in `ruff.toml`, und zwar auf 88

`ruff.toml` trug keinen `line-length`-Eintrag und lief damit auf dem ruff-Default 88. Von aussen ist eine Abwesenheit nicht von einer Entscheidung zu unterscheiden — und weil 24 der 32 in `SKILL.md` gezählten Portfolio-Repos auf 100 stehen, liest sich ausgerechnet das Repo, das die Regel formuliert, wie der Ausreisser.

**Die naheliegende Korrektur wäre die falsche gewesen.** Die Regel in «Portfolio-Hygiene» lautet nicht «wie die Mehrheit», sondern *«der schmalste Wert im Portfolio schreibt den Code»*. Der schmalste konfigurierte Wert ist 88 (`swiss-snb-mcp`). Gemessen mit ruff 0.15.8 über den ganzen Baum: bei 88 sind alle 58 Dateien formatgerecht, bei 100 würden **42 von 58** umformatiert (110: 43, 120: 44). Diese 42 Dateien enthalten Ausdrücke, die bei 88 umgebrochen sind und bei 100 zusammengezogen würden — ein Wechsel auf 100 brächte sie auf Zeilen bis 100 Spalten, und jede davon ist in einem 88er-Repo ein Umbruch. Der Wechsel würde den Bruch aus `OPS-005`, fünfte Ausprägung, also **erzeugen** statt beseitigen.

Deshalb Variante (b): 88 bleibt, steht aber explizit da, mit Messung und Begründung im Kommentar darüber. `tests/test_ruff_line_length.py` bindet den Wert an die Prüfschleife in `SKILL.md` — geprüft wird nicht «ist 88», sondern «ist der schmalste der dort geprüften Breiten». Sinkt der Boden im Portfolio, wird der Test rot, statt eine überholte Zahl zu zementieren.

Was der Eintrag **nicht** leistet, steht ausdrücklich dabei: Kopiertauglichkeit. Eine hier bei 88 umgebrochene Zeile will ein 100er-Repo zusammenziehen; der Bruch bleibt, nur in der anderen Richtung. Die Konfiguration entscheidet den lokalen Boden, die Schleife über alle Breiten (`OPS-005` Modus 3) entscheidet die Kopierbarkeit.

### Geändert — Das Description-Issue sagt, wie man den Guard über die Reparatur informiert

Real beobachtet: Die Repo-Description wurde korrigiert, und das Issue blieb offen. Der Guard schliesst es beim nächsten Lauf, der die Description korrekt findet — aber eine Description-Änderung erzeugt keinen Push, und der `push`-Auslöser des Workflows hört nur auf `checks/**` und zwei Dateien. Das nächste Ereignis wäre der Montags-Cron gewesen. **Der Guard merkt keine Reparatur, er merkt erst den nächsten Anlass.**

Der Auslöser fehlte nicht — `workflow_dispatch` ist seit jeher konfiguriert. Es fehlte der Satz, der jemandem sagt, dass er ihn drücken soll. `render_body()` nennt jetzt Tab, Workflow und Schaltfläche und beziffert, was das Auslassen kostet: offen bis Montag, obwohl erledigt.

Zwei Tests dazu, weil der Text allein nur die halbe Aussage trägt: einer verlangt den Hinweis im Body, einer prüft, dass `repo-description.yml` den manuellen Auslöser überhaupt anbietet. Ohne den zweiten könnte der Body auf einen Knopf verweisen, den es nicht gibt.

### Geändert — Die Ketten-Tabelle führt zehn Checks für `mcp-transport-hardening-skill` statt drei

Jener Skill ist auf **v2.0.0** gegangen und von sieben auf zwölf Regeln gewachsen, entlang der Spec `2026-07-28`. Die Tabelle nannte weiterhin drei Checks — `SDK-006`, `ARCH-013`, `SEC-024` — und beschrieb damit den Stand vor dem Migrations-Layer, den dieses Repo mit `v2.0.0` selbst eingeführt hat. Beide Seiten waren einzeln aktuell und zusammen falsch.

Nachgetragen: `DEP-001` neben `SDK-006` für den Versions-Cap, `ARCH-015`–`ARCH-017` für die Stateless-Regel, `SCALE-008` für die Pflichtheader, `SCALE-009`/`SCALE-010` für die Legacy-SSE-Ablöse, `HITL-006` für MRTR, `SEC-025`/`SEC-026` für die Auth-Härtung. In `README.md`, `README.de.md` und `SKILL.md`.

**Und eine Zahl, die schon vorher nicht stimmte.** Der Absatz darunter begann mit «Zwei der Transport-Hardening-Regeln haben hier kein Gegenstück» und zählte dann «die über den Bind» **und** «die drei zur Beweisführung» auf — eins plus drei, angekündigt als zwei. Er zählte Kategorien und las sich wie Regeln. Korrigiert und zugleich nachgeführt, denn seit `DRIFT-003` (Katalog v1.2.0) stimmte auch der Inhalt nicht mehr: Es sind **drei** Regeln ohne Gegenstück (Bind, Mutationstest, Harness-Fallen) und **eine** nur teilweise abgedeckte (Negativtests — `DRIFT-003` fängt die Klasse, nicht den Transportfall). Dazu die Bereichsgrenze in einem Satz, der in beiden Repos gleich lautet: *Jener Skill sagt, wie man eine Kontrolle verdrahtet und woran man sieht, dass sie trägt; dieser Katalog prüft, ob sie da ist.*

Die Frage im Manifest (`docs/quality-chain.json`) lautet neu «Does it come up, turn away the right callers, and stay stateless?» — der Zustandslosigkeits-Teil fehlte, und das Manifest ist die Quelle, aus der die Tabellen in allen fünf Repos gespeist werden. `docs/hub-readme.md` mitgezogen.

### Hinzugefügt — `FID-006`: Antwortstruktur bestätigen, bevor gezählt wird

Der Abgleich gegen `mcp-data-fidelity-skill` v1.6.0 (neun Regeln) hat gezeigt: Regel 6 — die Antwortstruktur bestätigen, bevor gezählt wird — hatte im Katalog **keinen** Check. Die §2.5-Prüfung ist damit bei Frage 3 gelandet, nicht bei 1 oder 2:

- `FID-003` behandelt die Leermenge bei **korrekter** Abfrage. Hier war die Abfrage korrekt und der **Leser** falsch.
- `DRIFT-002` liegt daneben, nicht darauf: Dort wird ein **anderer** Datensatz geliefert, hier **keiner**.
- Keine Klausel war zu eng, keine Verification zu schmal. Eine eigene Prüfdimension.

**Belegfall** (MCP Registry, 2026-07): Eine Abfrage lieferte konsequent nichts. Die Felder liegen unter `servers[].server.*`, gelesen wurde eine Ebene höher — syntaktisch einwandfrei, semantisch blind. `payload.get("servers", [])` macht aus jeder Strukturänderung stillschweigend ein gültiges leeres Ergebnis; für das Modell nicht von «die Quelle kennt das nicht» zu unterscheiden, also dieselbe Konfabulations-Einladung wie in `FID-003` — nur mit einer Ursache, gegen die kein Hinweis-Text hilft.

Der Check verlangt ausdrücklich **keine** vollständige Schema-Validierung, sondern nur die Bestätigung dessen, was der Code tatsächlich anfasst. Alles darüber hinaus bricht bei jeder harmlosen Erweiterung upstream, und ein Wächter, der nach dem zweiten Fehlalarm abgeschaltet wird, ist keiner. Querverweis auf `DRIFT-004`: Mocks fangen diese Klasse prinzipiell nicht, weil das Fixture die angenommene Struktur abbildet — sie fällt nur gegen die echte Antwort auf.

#### Entscheidung: `adoption: advisory`, und warum der «Handvoll»-Satz nicht dagegen steht

Nach §2.3 startet ein neuer Check `advisory`. Dagegen stand der Satz in beiden READMEs, die Brücke solle «eine Handvoll neuer Checks tragen, nicht volllaufen» — sie trug achtzehn. Nachgerechnet trägt das Argument nicht:

**Achtzehn sind nicht achtzehn gewöhnliche Checks.** Vierzehn davon sind die Migrations-Kohorte mit benanntem Ausgang (Abschluss-Gate Welle D), vier sind gewöhnlich — und vier weitere (`DEP-001`, `DRIFT-006`, `OBS-007`, `ARCH-014`) sind bereits hinübergegangen. Der Satz beschreibt die Gegenmassnahme, und die funktioniert. Der eigene Wächter misst es genauso: `test_the_mechanism_is_not_a_blanket_demotion` zählt den Rest **ohne** die Kohorte — aktuell vier, Schwelle elf. `FID-006` macht fünf.

**Sachlich wäre `enforced` der Fehler, gegen den §2.3 existiert.** Das Fail-Pattern `payload.get("servers", [])` ist das normale Idiom, nicht die Ausnahme. `high` auf `tools_make_external_requests == true` am Merge-Tag hätte fast jeden Datenquellen-Server rot gefärbt — für eine Eigenschaft, nach der nie jemand gefragt hat. So werden Checks zurückgenommen statt übernommen.

`FID-006` gehört **nicht** zur Migrations-Kohorte und geht nicht mit ihr ab. Er verlässt `advisory` nach dem ersten Portfolio-Durchlauf, der zeigt, wie viele Server die Antwortstruktur bestätigen. Die Promotion wird nach §2.3 Schritt 2 auf **ausgewertete Advisory-Findings** gestützt, nicht auf «Rückstand bewusst akzeptiert».

**Kein §5-Auslöser.** Ein neuer Check ist weder a) noch b), c), d) oder e), und `advisory` blockiert ohnehin nichts. `docs/re-audit-queue.md` bleibt unverändert.

`spec_baseline: beide` steht im Frontmatter **ausdrücklich**, obwohl es der Vorgabewert ist und die übrigen `FID`-Checks das Feld weglassen: Der Fund stammt aus dem Juli 2026, mitten aus der Migration, und ohne die Angabe liest er sich wie ein Migrations-Check. Er ist keiner — die Fehlerklasse hängt an der Struktur der Quelle, nicht am Protokollstand.

### Geändert — `ARCH-020` misst dieselben zwei Grössen auch auf Datenresultaten

Die Regeln 7 und 8 aus `mcp-data-fidelity-skill` v1.6.0 (deterministische Reihenfolge, ehrliches `ttlMs`) sind von `ARCH-020` bislang nur zur **Protokoll-Hälfte** abgedeckt. Die Datentreue-Hälfte fehlte. Bewusst **kein** eigenes `FID-007`: Nach §2.5 ist das Frage 2 — die richtige Sache am zu kleinen Umfang.

**a) Der Pagination-Schnitt.** `ARCH-020` prüfte die Reihenfolge von `tools/list` über Prozessgrenzen. Dieselbe Ursache trifft Query-Resultate härter: Bei instabiler Ordnung erscheint ein Datensatz, der zwischen dem Abruf von Seite 1 und Seite 2 die Position wechselt, doppelt oder gar nicht. Das ist Recall-Verlust — dieselbe stille Unvollständigkeit wie `FID-001`, nur beim Blättern statt beim Filtern, und bei korrekt gesendeten Parametern. Neuer Modus 4: zwei aufeinanderfolgende Seiten, `set(ids1) & set(ids2)` leer **und** die Vereinigung so gross wie die Summe. Beide Assertions, weil die Schnittmenge nur den doppelten Datensatz fängt und der verlorene der stille ist.

**b) `ttlMs` aus der Quellen-Frische.** Das bestehende Kriterium «kein Wert oberhalb der Änderungsfrequenz der Quelle» bezog sich auf die fünf `CacheableResult`-Methoden. Für Datenresultate gilt es schärfer: abgeleitet aus `source_freshness` (publizierte Kadenz, `Last-Modified`, `Cache-Control`), gedeckelt auf die nächste Publikation. Unbekannte Kadenz heisst **kurzer** Wert, nicht komfortabler — die andere Richtung liefert veraltete Daten unter dem Anschein von Frische.

**§2.5-Gegenfehler geprüft, hält.** Beide Punkte hängen an genau den zwei Grössen des bestehenden Checks: **ein totaler Sortierschlüssel** und **ein begründeter `ttlMs`**. Kein drittes Thema, kein sachfremdes «oder» in den Pass-Criteria, der Fix bleibt derselbe Handgriff an derselben Stelle. Wäre beim Schreiben ein drittes Thema aufgegangen, wäre es ein eigener Check geworden.

**`evidence_required` bleibt bei 3.** Der Reflex wäre gewesen, es mit zwei neuen Modi anzuheben. Beide neuen Kriterien sind aber **bedingt** — sie greifen nur, wo paginiert wird beziehungsweise wo Datenresultate ein `ttlMs` tragen. Ein harter Boden von 4 verlangte von Servern ohne Pagination eine Beobachtung, die es nicht geben kann, und zwänge damit zu einer erfundenen: die `OPS-005`-Fehlerklasse in Gegenrichtung.

#### Baseline-Spannung: benannt statt still geschlossen

`ARCH-020` trägt `spec_baseline: 2026-07-28`, der Pagination-Verlust existiert aber auch auf `2025-11-25` — er hängt an der Quelle und am Sortierschlüssel, nicht am Protokollstand. Ein Server der alten Baseline wird also nicht dagegen gemessen, obwohl der Fehler dort auftreten kann.

**Entscheidung: als bekannte Lücke in die Description, nicht `beide`.** Nicht aus Bequemlichkeit — «nur die Reihenfolge-Hälfte auf `beide`» ist im Schema gar nicht ausdrückbar: `spec_baseline` gilt pro Datei, nicht pro Kriterium. Den ganzen Check auf `beide` zu ziehen würde `ttlMs` und `cacheScope` gegen Server messen, deren Protokoll diese Felder nicht kennt, und dort einen Falsch-Fail erzeugen — genau dort, wo der Check schweigen soll. Die Lücke steht deshalb ausgeschrieben in der Description, samt Schlusszug: Verdient die Reihenfolge-Hälfte eine eigene Reichweite, wird sie beim Abschluss von Welle D ein eigener Check, wenn ohnehin über den Verbleib der Kohorte entschieden wird — und nicht als stille Ausweitung heute.

Damit löst diese Änderung **keinen** §5-Auslöser aus: Die Reichweite bleibt, wo sie war. Hätte sie sich bewegt, wäre es §5b gewesen — und selbst dann folgenlos, weil `ARCH-020` `medium` und `advisory` ist und Punkt 5 erst ab `high` greift. Festgehalten, damit die Nicht-Auslösung eine geprüfte Aussage ist und keine Auslassung.

### Geändert — `ARCH-020` prüft den Wertevorrat von `cacheScope`, nicht nur seine Angemessenheit

Der Check fragte, ob `"public"` an der richtigen Stelle steht. Er fragte nie, ob der gesendete Wert überhaupt einer der **zwei** ist, die SEP-2549 definiert. Ein Server, der `cacheScope: "session"` ausliefert, bestand deshalb sämtliche Kriterien: Er ist nicht `"public"` an falscher Stelle, und `resources/read` liefert nicht `"public"` — mehr wurde nicht gefragt. Die Description nannte den Wertevorrat seit v2.0.0 im ersten Absatz; kein Kriterium las ihn.

**Belegfall (Portfolio, 2026-08).** `mcp-data-fidelity-skill` lieferte in `reference/patterns.py` einen Copy-Paste-Baustein mit `Literal["public", "session"]` aus, samt Testrezept `assert result.cache_scope == "session"` — der Einstieg für die datenabfragenden Server des Portfolios. Dort in PR #10 korrigiert. Hier zählt die andere Hälfte: Ein Server, der dem Baustein gefolgt wäre, hätte dieses Audit sauber bestanden. Damit ist es kein hergeleiteter Vorschlag, sondern ein eingetretener Fall.

**Warum die Wirkung die Gegenrichtung der Absicht ist.** «Session» meint enger als öffentlich. Eine Zwischeninstanz, die den Wert nicht kennt, behandelt ihn wie ein fehlendes Feld — also **weiter** als `"private"`. Der vorsichtig gemeinte Wert ist der laxere. Genau deshalb genügt es nicht, ihn als Stilfrage zu führen.

**§2.5 geprüft, Ausgang Frage 2.** Nicht Frage 1: `applies_when` ist `always`, kein Server war ausgeschlossen. Nicht Frage 3: Es ist keine eigene Prüfdimension — es ist dasselbe Feld, dieselbe Codezeile, derselbe Fix wie beim bestehenden `cacheScope`-Kriterium. Der Check prüfte die richtige Sache am zu schmalen Umfang: die Angemessenheit des Wertes, nicht seine Zulässigkeit. Verification erweitert, kein `ARCH-022`.

**Gegenfehler geprüft, hält.** Kein sachfremdes «oder» in den Pass-Criteria — die Erweiterung hängt am selben Feld, und der Fix bleibt ein Handgriff an einer Stelle («`"session"` → `"private"`»).

**`evidence_required` bleibt bei 3.** Die Werteprüfung braucht keine neue Beobachtung: Modus 2 holt `cacheScope` ohnehin ab und bekommt nur ein zusätzliches `scopeOk`-Feld im `jq`. Eine Anhebung auf 4 verlangte eine Beobachtung, die im selben Aufruf schon enthalten ist.

**§2.6 mitgeführt — und einmal am eigenen Rezept vorgeführt.** Der erste Entwurf von Modus 1 filterte die `cacheScope`-Zeile auf ein festes Fenster und meldete beim Belegfall **nichts**: In der Signatur steht `"session"` hinter dem Fenster, und in der `return`-Zeile kommt der Feldname gar nicht vor. Ein Grep, der genau dort schweigt, wo der einzige gemessene Fall liegt, ist die Fehlerklasse dieses Paragraphen. Modus 1 zeigt jetzt Kontext statt zu filtern, sagt ausdrücklich, dass er den Wertevorrat **ansieht und nicht entscheidet**, und führt den Belegfall als Beispiel mit. Entschieden wird in Modus 2, mit drei unterscheidbaren Ausgängen als Tabelle: Feld fehlt, Wert unzulässig, Wert zulässig. Ohne jeden Treffer in Modus 1 ist der Ausgang `todo`, nicht `pass`.

**Gegenrichtung als Test:** `tests/test_catalog_criteria.py` bekommt eine dritte Klasse. Sie hält den Katalog daran, in seinen **Remediation**-Blöcken keinen unzulässigen `cacheScope` zu lehren — das ist die Copy-Paste-Fläche, und genau über eine solche kam der Belegfall zustande. Nur die Remediation wird gelesen: Anti-Patterns *gehören* in Description, Verification und Common Failures, wo `ARCH-020` `"session"` ab jetzt absichtlich nennt; sie mitzuscannen würde eine korrekte Warnung als Fehler melden. Dazu ein zweiter Test, der das neue Kriterium selbst festnagelt — verschwindet es, muss der Wächter mit ihm verschwinden und nicht still davor. Beide Gegenproben sind gelaufen und haben angeschlagen.

**Kein §5-Auslöser** — obwohl es der Sache nach §5c ist: Der Check hat die falsche Sache als bestanden ausgewiesen. Punkt 5 greift erst ab `high`, `ARCH-020` ist `medium` und `advisory`, und ein Verdikt hat sich damit nie auf diesen Check gestützt. `docs/re-audit-queue.md` bleibt unverändert. Festgehalten, damit die Nicht-Auslösung eine geprüfte Aussage ist und keine Auslassung — und mit der Gegenrechnung dazu: Wäre `ARCH-020` `high`, stünde hier eine Warteschlange.

Keine Katalogzahl bewegt sich: 113 Checks, zwölf Kategorien, kein neuer Check.

### Geändert — `FID-003` kennt den dritten Ausgang: die Rückfrage

Der Abschnitt «Diese Abgrenzung gilt in beide Richtungen» kannte zwei Ausgänge: Leermenge und Transport-/Autorisierungsfehler. MRTR (`HITL-006`, Baseline `2026-07-28`) hat einen dritten dazugestellt, und er ist der gefährlichste, weil er **erfolgreich aussieht**: HTTP 200, wohlgeformtes Result, keine Treffer darin.

Drei disjunkte Zustände, unterscheidbar an genau einem Feld — neu als Tabelle im Check:

| Zustand | Kennzeichen | Nächster Schritt |
|---|---|---|
| Rückfrage | `resultType: "input_required"`, `inputRequests`, `entries` **fehlt** | Eingabe beschaffen, Request wiederholen |
| Null-Treffer | normales Result, `entries: []`, `hint` nach `FID-003` | Query verbreitern |
| Fehler | `isError` | Konfiguration prüfen |

`entries` **fehlt** bei der Rückfrage, statt leer zu sein: Ein leeres `entries` ist bereits die Aussage «nichts gefunden», und wer auf `len(entries)` prüft — die meisten Konsumenten — liest die Rückfrage sonst als Null-Treffer.

Die beiden Vermischungen kosten in verschiedene Richtungen, und beide sind neu Pass-Criteria: Ein `hint` auf einer Rückfrage schickt das Modell zur Wildcard, **während gar nicht gesucht wurde**; ein `inputRequests` auf einer Leermenge lässt den Client ins Leere retryen. Dazu Modus 4 (Disjunktheits-Test mit Gegenprobe) und drei Zeilen in den Common Failures.

`spec_baseline` von `FID-003` bleibt unverändert. Der dritte Ausgang gilt nur auf `2026-07-28` und steht deshalb als **Bedingung im Kriterium** («Auf `2026-07-28`, sofern das Tool `input_required` zurückgeben kann: …»), nicht als neue Klausel — dieselbe Form, in der der Check schon den Fehlerpfad führt.

Querverweis in **beide** Richtungen zwischen `FID-003` und `HITL-006`: `HITL-006` prüft Retry-Idempotenz und die Abgrenzung gegen gewöhnliche **Fehler**, aber nicht die Disjunktheit gegen den **Null-Treffer**. Die gehört zu `FID-003`, weil sie an der Leermenge hängt und nicht am Rückfrageprotokoll.

### Geändert — Katalogzahlen und Wächter auf 113

`112 → 113` in `checks/MANIFEST.txt`, `SKILL.md` (Intro, `FID`-Zeile `5 / 5` → `6 / 6`, Total), beiden READMEs (Kurzbeschreibung, Badge, «~30 aus 113», Provenance-Zeile `FID-*`, Kategorien-Tabelle, Total mit `56 → 57 high`, Advisory-Absatz `achtzehn → neunzehn`, Katalog-Zeile) und der `Stand:`-Zeile in `docs/roadmap.md`. Die Kategorienliste in `.claude/commands/audit-mcp.md` bleibt bei zwölf und wurde geprüft — sie ist laut `tests/test_command_counts.py` die einzige Zahl im Repo, deren Fehler das Verhalten ändert.

Drei Lock-Tests nachgezogen, alle drei mit dem Kommentar am Fundort: die `advisory_ids`-Liste und die Zahlwörter in `tests/test_adoption_stage.py` (`19: nineteen / neunzehn`), die Kategorienverteilung in `tests/test_parse_catalog.py`, die Katalog-Grösse in `tests/test_applicability.py`.

**Die Obergrenze der `srgssr`-Anwendbarkeit wurde ausdrücklich *nicht* angehoben.** Sie steht bei 62, gemessen sind jetzt 61 — `FID-006` greift für dieses Profil (`tools_make_external_requests: true`), und die Schranke hat trotzdem noch Luft. Eine Grenze, die bei jedem neuen Check mitwandert, prüft die Katalog-Grösse statt der Grammatik-Drift, gegen die sie geschrieben wurde.

`832 Tests grün`, darunter `test_skill_counts`, `test_readme_counts`, `test_command_counts`, `test_parse_catalog`, `test_catalog_criteria` und `test_repo_description`.

Die GitHub-Repo-Description muss von Hand auf 113 gesetzt werden — `tools/check_repo_description.py` meldet die Abweichung absichtlich nur, statt sie zu schreiben.

**Einstufung: minor, also `v2.1.0`.** Ein neuer Check erweitert den Katalog, ohne bestehende Reichweiten oder Profil-Felder zu ändern; die beiden Erweiterungen bleiben innerhalb ihrer Checks. Der Release wird wie schon bei `v2.0.0` in einem eigenen `chore(release)`-Commit geschnitten — dort wandert dieser Block unter die Versionsüberschrift und die `--skill-version`-Literale in `SKILL.md` sowie die `**Version:**`-Zeilen beider READMEs ziehen nach. Diese Änderung schneidet ihn nicht selbst: Unter `[Unreleased]` liegt bereits Arbeit aus anderen Strängen, und die gehört nicht rückwirkend in eine Version, die dieser Commit benennt.

### Hinzugefügt — `docs/re-audit-queue.md`: welche bestandenen Audits nicht mehr gelten

`v2.0.0` hat zwei §5c-Auslöser ausgelöst und niemandem gesagt, wen sie treffen. Die Liste beantwortet das mit Datum, Auslöser je Server und Herkunft jeder Zahl.

Drei Stufen statt einer Aufzählung: vier Server, bei denen **beide** korrigierten Checks greifen (`auth_model: API-Key`); zwei mit einem Audit gegen einen überholten Katalogstand; der Rest unter `OBS-001` allein, mitzunehmen beim nächsten ohnehin anstehenden Anlass. §5 verlangt ausdrücklich kein automatisches Reaudit aller Server.

**Was bewusst nicht drinsteht:** Die vierzehn Migrations-Checks lösen **kein** §5b aus. §5b greift, wenn ein *blockierender* Check Server erreicht, die vorher nicht dagegen gemessen wurden — die vierzehn sind `advisory`. Sie aufzuführen hätte 42 Server unter einen Auslöser gestellt, den es nicht gibt, und die beiden echten Gründe darin untergehen lassen.

Die Datei ist eine Momentaufnahme und keine gepflegte Liste — mit Datum im Kopf. Ein Dokument, das vorgibt immer aktuell zu sein, ist nach dem zweiten Release falsch, ohne dass es jemand merkt. Der maschinelle Stand bleibt im Tracker; hier steht die Begründung, die dort nicht hinpasst.

### Behoben — Zwei auditierte Server fehlten im Audit-Tracker

`lindas-mcp` und `swiss-housing-mcp` stehen im Index (`portfolio.json`, `scope: core`, `audit: published`) und hatten veröffentlichte Audits — im Notion-Tracker gab es sie nicht. Damit waren sie aus jedem tracker-getriebenen Portfolio-Lauf heraus, und ihre Findings wurden nirgends geführt.

Das ist die `openparldata-mcp`-Lücke eine Ebene höher: `--verify-inventory` prüft Server gegen `portfolio.yaml`, aber **niemand prüfte `portfolio.yaml` gegen den Index**. Die Differenz fiel nur auf, weil das Briefing von 42 Servern sprach und der Tracker 40 zeigte.

Beide sind nachgetragen. `lindas-mcp` mit einem aus `applicability.json` seines Laufs **abgeleiteten** Profil; bei `swiss-housing-mcp` bleiben Transport, Auth-Modell, Schreibzugriff und Deployment **leer**, weil jener Lauf keine `applicability.json` hinterliess und die Abwesenheit eines Checks in `verification-results.json` seine Unanwendbarkeit nicht belegt. Das Validierungs-Gate stoppt das nächste Audit, bis die Felder erhoben sind — so gewollt. Beide Notizfelder tragen die Herkunft.

### Behoben — Repo-URL von `swiss-electricity-mcp` zeigte ins Leere

Der Tracker führte `.../swiss_electricity_mcp` (Unterstriche); das Repo heisst `swiss-electricity-mcp` (Bindestriche). Unter der alten URL scheitert jeder Clone — `audit-portfolio.sh` hätte den Server übersprungen, und ein übersprungener Server sieht in der Zusammenfassung aus wie ein Server ohne Befunde.

### Geändert — Tracker trägt `SDK-Sprache`, beide neuen Spalten sind gefüllt

Die Spalte fehlte seit jeher; `build_profile` nahm für jeden Server stillschweigend `Python` an. Angelegt und für alle 42 Zeilen gesetzt — **belegt**, nicht angenommen: Jeder aktive Server führt in `portfolio.json` eine `pypi_dist`, und PyPI ist Python-only. Zwei Manifeste zusätzlich direkt gelesen.

`MCP-Spec-Version` ist ebenfalls für alle 42 gesetzt (`2025-11-25`), übernommen aus `portfolio.json` (`current_mcp_spec_baseline`) statt geraten.

### Behoben — Die Setup-Anleitung lief auf Windows nicht, und `OPS-007` hatte keinen Wächter

Ein Benutzer folgte Schritt 3 des Notion-Setups und bekam `NOTION_TOKEN env var not set`. Die Anleitung dokumentierte genau einen Weg:

```bash
export NOTION_TOKEN="ntn_..."
```

`export` ist kein PowerShell-Befehl. Das Repo unterstützt Windows ausdrücklich — die Testmatrix fährt `windows-latest`, der Quickstart trägt einen eigenen `powershell`-Block —, und trotzdem war der einzige dokumentierte Weg zum Token für diese Plattform nicht ausführbar.

**Das ist `OPS-007`, angewandt auf das Repo, das ihn geschrieben hat.** Der Check entstand aus `#70`: `pip install pre-commit && pre-commit install`, und `&&` ist in PowerShell 5.1 ein Syntaxfehler. Behoben in `#71` — **ohne Wächter**. Die Klasse kam zurück, und sie ist genau dann aufgefallen, wenn es am teuersten ist: bei jemandem, der das Setup zum ersten Mal durchläuft und die Ursache nicht erkennen kann.

Drei Fundstellen behoben:

| Ort | Was brach |
|---|---|
| `README.md` / `README.de.md`, Setup Schritt 3 | `export` ohne PowerShell-Entsprechung |
| `.claude/commands/audit-mcp.md` | `ls … && wc -l …` in einem Befehl, den der Agent auf der Zielplattform ausführt |

**Der Wächter, der beim ersten Mal fehlte:** `tests/test_shell_portability.py`. Er scannt README-Fassungen, `SKILL.md`, die Slash-Commands und `docs/` nach `export VAR=` und ` && ` — in Code-Blöcken **und** in Inline-Code — und verlangt eine PowerShell-Entsprechung innerhalb von vier Zeilen. `checks/` ist bewusst ausgenommen: Dessen Snippets sind Beispiele für fremde Repos, nicht Anleitungen für dieses.

**Der Scanner hat sich zuerst selbst belogen.** Seine erste Fassung verlangte die Code-Fence am Spaltenanfang. Die README-Blöcke stehen eingerückt in einer nummerierten Liste, also betrat er sie nie und meldete **einen Fund statt vier** — und eine niedrige Zahl liest sich wie eine gute Nachricht. Aufgefallen ist es nur, weil vorher ein gewöhnlicher `grep` drei Treffer gezeigt hatte und die Zahlen nicht zusammenpassten. `TestTheScannerActuallyDetects` hält das jetzt fest: vier gepflanzte Verstösse, die gefunden werden müssen, vier zulässige Muster, die keinen Fehlalarm auslösen dürfen, und ein Test, dass ein weit entfernter PowerShell-Block **keine** Entschuldigung ist.

19 Tests. Drei Mutationen gegengeprüft — PowerShell-Block entfernt, Fence-Regex auf den Originalfehler zurückgedreht, `&&` wieder eingesetzt. Alle drei schlagen an, die zweite genau an dem Fall, den die erste Scanner-Fassung übersah.

### Geändert — Setup nennt jetzt alle drei Tracker-Properties

Schritt 2 des Notion-Setups nannte nur `Org-Kontext`. Ein frisches Setup nach dieser Anleitung hätte `MCP-Spec-Version` und `SDK-Sprache` nicht angelegt — also genau die Lücke reproduziert, die v2.0.0 gerade sichtbar gemacht hat. Neu als Tabelle, mit der Spalte, auf die es ankommt: **was der Default kostet**, wenn die Property fehlt oder die Zelle leer bleibt.

## [v2.0.0] — 2026-08-04 — Zwei Protokollstände, und ein Katalog der sagt gegen welchen er misst

### Hinzugefügt — Dual-Baseline `2025-11-25` + `2026-07-28`, vierzehn neue Checks, zweite Anwendbarkeits-Achse

Die MCP-Spec `2026-07-28` entfernt Sitzungen, den `initialize`-Handshake und die SSE-Resumability. Damit messen fünf Checks des Katalogs einen Gegenstand, den es nicht mehr gibt, und vierzehn Fragen hatte er noch nie gestellt. Während der Migrationswellen A–D stehen beide Protokollstände gleichzeitig im Portfolio — der Katalog muss ab jetzt sagen können, **gegen welchen** er misst.

**Warum `2.0.0` und nicht `1.8.0`.** Drei Gründe, jeder für sich ausreichend: Das Profil bekommt ein Pflichtfeld ohne Default, das jedes bestehende Profil ungültig macht. Fünf Checks ändern ihre Reichweite. Und `catalog_hash` bewegt sich, womit die Trendlinie portfolioweit bricht (§6.2).

#### Neue Achse: `spec_baseline` im Check, `mcp_spec_version` im Profil

Jeder Check trägt neu ein Frontmatter-Feld `spec_baseline` (`2025-11-25` / `2026-07-28` / `beide`, Default `beide`), jedes Profil ein Pflichtfeld `mcp_spec_version`. Der Abgleich läuft als **eigene Stufe vor** der `applies_when`-Auswertung.

**Technisch wäre das eine Klausel gewesen** — `mcp_spec_version == "2026-07-28"` ist ein gewöhnlicher Feldvergleich, der Evaluator hätte ihn ohne Änderung verarbeitet. Die Trennung kauft genau eine Sache, die die Grammatik nicht kann: einen **eigenen Grund im Report**.

| Reason | Bedeutung |
|---|---|
| `no-match` | Das Profil beschreibt nicht die Art Server, um die es geht |
| `baseline-mismatch` | Geprüft und ausgeschlossen: der Check misst die andere Revision |
| `baseline-unresolved` | **Nicht geprüft** — das Profil nennt keine `mcp_spec_version` |

In einer `applies_when`-Klausel fielen die ersten beiden zusammen, und der dritte könnte gar nicht entstehen: Ein fehlendes Feld löst `UnknownFieldError` aus, was der Katalog-Evaluator auf «nicht anwendbar» abbildet — «nie gefragt» würde zu «ausgeschlossen». Das ist der Fehler aus §2.6, eine Ebene höher. `eval_applicability.py catalog` exitet deshalb mit **3**, sobald ein Check unresolved bleibt, und `tests/test_spec_baseline.py` verbietet `mcp_spec_version` in jeder `applies_when`-Klausel.

Der Applicability-Report nennt baseline-bedingte Ausfälle **namentlich**. Über eine Server-Migration bewegen sie 11 Checks in die eine und 5 in die andere Richtung; unberichtet liest sich das als sauberer Lauf über einen Katalog, der so nie gelaufen ist.

`mcp_spec_version` ist ein **geschlossenes Vokabular** (`2025-11-25`, `2026-07-28`). Das ist die `transport: HTTP`-Lehre aus v1.3.1, eine Achse weiter: Eine Schreibweise, gegen die niemand vergleicht, wirft keinen Fehler — sie lässt jeden baseline-tragenden Check als `baseline-mismatch` durchfallen und halbiert den Katalog im Stillen. `beide` steht bewusst **nicht** im Vokabular: Es ist eine Antwort, die ein Check geben darf, nie ein Server.

#### Vierzehn neue Checks — alle `advisory`

| ID | Titel | Baseline | Quelle | Severity |
|---|---|---|---|---|
| `ARCH-015` | Stateless-Konformität: kein `initialize`, keine Server-Sitzung | 2026-07-28 | SEP-2575, SEP-2567 | high |
| `ARCH-016` | `server/discover` implementiert — der RPC ist MUSS | 2026-07-28 | SEP-2575 | high |
| `ARCH-017` | Zustand nur über server-geprägte Handles als Tool-Argumente | 2026-07-28 | SEP-2567 | high |
| `ARCH-018` | `resultType` auf allen Results | 2026-07-28 | SEP-2322 | medium |
| `ARCH-019` | Roots/Sampling/Logging: kein Neubau, Bestand mit Fristdatum | beide | SEP-2577, SEP-2596 | medium |
| `ARCH-020` | `ttlMs`/`cacheScope` und deterministische Reihenfolge | 2026-07-28 | SEP-2549 | medium |
| `ARCH-021` | Extensions deklariert und versioniert; Tasks nicht im Core | 2026-07-28 | SEP-2663 | medium |
| `SCALE-008` | `Mcp-Method`/`Mcp-Name` als Pflichtheader | 2026-07-28 | SEP-2243 | high |
| `SCALE-009` | Legacy HTTP+SSE abgeschaltet — mit Datum | beide | SEP-2596 | high |
| `SCALE-010` | `subscriptions/listen` statt GET und `resources/subscribe` | 2026-07-28 | SEP-2575 | medium |
| `HITL-006` | MRTR: `input_required`, Retry, Idempotenz | 2026-07-28 | SEP-2322 | high |
| `SEC-025` | RFC-9207-`iss`-Validierung vor dem Code-Einlösen | 2026-07-28 | SEP-2468 | high |
| `SEC-026` | CIMD statt DCR; Credentials issuer-gebunden | beide | PR 2858, SEP-2352, SEP-837 | high |
| `SEC-027` | `x-mcp-header`: Allow-List für Header aus Tool-Parametern | 2026-07-28 | SEP-2243 | high |

Katalog: 98 → **112 Checks**. `ARCH` 14 → 21, `SCALE` 7 → 10, `SEC` 24 → 27, `HITL` 5 → 6.

**Alle vierzehn kommen als `advisory` herein**, und das ist keine Aufweichung. Die Wellen A–D laufen erst an; `enforced` wäre am Tag des Merges ein rotes Portfolio für ein Protokoll, das noch kein Server spricht — genau der Ablauf, gegen den §2.3 geschrieben wurde. Sie verlassen die Brücke **gemeinsam als Abschluss-Gate von Welle D**, nicht einzeln.

Zur Zahl: Der Stand je Server steht in `portfolio.json` (`mcp_spec_version`, `migration_wave`) und wird hier bewusst **nicht** zitiert. Eine frühere Fassung dieses Eintrags schrieb «39 von 42 Servern» — die Zahl stammte aus der SDK-Verteilung (39 Server auf `mcp` 2.x, 3 auf standalone `fastmcp`) und sagt über die Spec-Version nichts. Zwei Merkmale mit derselben Zahl sind nicht dasselbe Merkmal; das ist `OPS-004`, begangen im eigenen CHANGELOG.

**Der Guard gegen Massen-Demotion musste dafür umgebaut werden, nicht abgeschaltet.** `advisory <= len(catalog) // 10` war für Checks kalibriert, die einzeln ankommen, und hätte bei 18 von 112 gefeuert. Der Reflex wäre gewesen, die Schwelle anzuheben — womit das Gate dauerhaft weg wäre. Stattdessen misst es jetzt die **Nicht-Migrations-Checks**, und die vierzehn Ausnahmen sind namentlich gepinnt: Ein zweiter Test verlangt, dass jede von ihnen tatsächlich `2026-07-28` benennt. Eine unbenannte Ausnahme wäre gewachsen — der nächste unbequeme Check hätte still eine Baseline bekommen und wäre aus der Zählung verschwunden.

#### Vier Checks korrigiert, von denen zwei schon vor dieser Migration falsch waren

Das ist der unangenehmere Teil des Release, und er hat nichts mit `2026-07-28` zu tun.

- **`OBS-001` führte «Schema-Mismatch» als Protocol Error.** Falsch seit `2025-11-25`: SEP-1303 verlangt Input-Validierungsfehler als **Tool Execution Error**, damit das Modell sich selbst korrigieren kann. Der Katalog hat acht Monate lang das Gegenteil seiner Quelle gelehrt — und ein `pass` daraus kann für einen Server vergeben worden sein, der Validierungsfehler als JSON-RPC-Error warf und damit jedes Modell in die Sackgasse schickte. Dazu die Fehlercode-Neuordnung aus `2026-07-28` (`-32002` → `-32602`; `-32020`…`-32099` reserviert).
- **`SEC-003` verlangte `WWW-Authenticate` und kannte den zweiten Discovery-Weg nicht.** SEP-985 richtet die Protected-Resource-Metadata-Discovery an RFC 9728 aus und macht den Header als Discovery-Weg optional, mit `.well-known`-Rückfall. Ein Server, der nur den Header setzt, hat den Check bestanden und ist für jeden RFC-9728-Client unauffindbar. Neu mit eigenem Verifikationsmodus.
- **`ARCH-012`** pinnte die `protocolVersion` an einer Stelle, die auf der neuen Baseline nichts mehr durchsetzt: Die Version reist pro Request in `_meta`, und eine Konstruktor-Konstante ohne Vergleich dagegen ist Dekoration. Neu mit Baseline-Tabelle und getrennten Pass-Kriterien.
- **`OBS-006`** liess die Trace-Kontext-Weitergabe offen; SEP-414 konventioniert sie (`traceparent`, `tracestate`, `baggage` in `_meta`).

**Die beiden erstgenannten sind Re-Audit-Auslöser nach §5c** — auf **beiden** Baselines, also für alle 42 Server. Ein Katalog, der sich geirrt hat, macht bestandene Audits nicht rückwirkend richtig.

Die Lehre ist in §2.4 verankert: Ein Check aus einem Spec-Changelog trägt neu seine **SEP-Nummer in `spec_ref`**. Ohne sie ist bei der nächsten Revision nicht feststellbar, ob er noch die aktuelle Fassung seiner Quelle wiedergibt — und genau das war der Zustand, in dem `OBS-001` acht Monate überlebt hat.

#### Sieben weitere Checks auf den Mechanismus-Wechsel nachgezogen

`ARCH-013` (welche Netzpfade es überhaupt noch gibt), `SDK-003` (`logging/setLevel` entfernt, `notifications/message` nur bei gesetztem `logLevel`), `HITL-001`/`HITL-002`/`HITL-003` (Sampling läuft über MRTR statt über serverinitiierte Requests), `HITL-005` (Bestätigung über MRTR — mit der neuen Doppelausführungs-Gefahr im Retry), `SEC-002` (Verweis auf die `iss`-Prüfung der Authorization-Response).

Vier weitere tragen nur eine Fussnote zum Sampling-Bezug: `SEC-015`, `SEC-023`, `CH-002`, `HITL-004`.

**`SEC-017` wurde geprüft und nicht geändert.** Der Grep nach `roots` traf dort `ALLOWED_ROOTS` — eine lokale Variable für Filesystem-Pfade, kein Bezug zum MCP-Roots-Feature. Ohne die Gegenprobe wäre er als betroffen gemeldet worden.

#### Fünf Checks verengt statt gelöscht

`SCALE-002`, `SCALE-003`, `SCALE-007`, `SDK-004` und `SEC-009` messen einen Gegenstand, den `2026-07-28` entfernt hat. Sie bekommen `spec_baseline: 2025-11-25` und **nennen im Kopf ihren Nachfolger**. Keine Umbenennung, keine Löschung: Löschen liesse die Frage mit dem Check verschwinden, und ohne Nachfolgerangabe wäre nicht auffindbar, wo sie jetzt gestellt wird. `SEC-009` (Session-ID-Bindung) geht in `ARCH-017` (Handle-Bindung) über — dieselbe Frage nach Entropie, Identitätsbindung und Ablauf, an einen anderen Gegenstand gestellt.

`SCALE-007` ist der Fall, den die Aufgabenstellung nicht auf dem Schirm hatte: SEP-2575 entfernt Resumability und `Last-Event-ID` **ersatzlos**. Ein abgerissener Antwortstrom verliert den laufenden Request, und der Client **MUSS** ihn neu stellen. Damit wird `ARCH-010` (Idempotency-Keys) auf der neuen Baseline strenger, nicht schwächer.

#### Sonstiges

- `tools/parse_catalog.py`: `spec_baseline` wird geparst; ein Tippfehler ist ein **harter Fehler** — dieselbe Behandlung wie bei `adoption`, aus demselben Grund. Neu `spec_baseline_counts()` und `ids_for_baseline()`.
- `tools/eval_applicability.py`: `baseline_applies()`, `baseline_summary()`, Baseline-Stufe in `evaluate_catalog()`, Exit **3** bei unresolved.
- `tools/validate_profile.py`: `mcp_spec_version` als Pflichtfeld mit geschlossenem Vokabular.
- `audit-notion-sync.py`: liest die Notion-Property **«MCP-Spec-Version»** (im Tracker angelegt als Select mit `2025-11-25` / `2026-07-28`). Vorbelegung `2025-11-25` — bewusst die konservative Richtung: Ein migrierter Server bekommt damit zu wenige Checks und fällt beim ersten Migrations-Finding auf, während der umgekehrte Fehler still bliebe.

  **Und die Vorbelegung meldet sich.** Zwei Stellen, weil eine nicht reicht:

  - `health` warnt, wenn die **Spalte** fehlt — für «MCP-Spec-Version» und, neu mitgefangen, für «SDK-Sprache». Letztere fehlte im Tracker seit jeher; `build_profile` liest sie seit v1.3.1 und hat für jeden Server stillschweigend `Python` angenommen. Ein TypeScript-Server wäre gegen die falschen SDK-Checks gemessen worden, ohne dass irgendwo etwas rot wird.
  - `pull` warnt, wenn die **Zelle** leer ist, und nennt die betroffenen Server **namentlich**. Das ist der Fall, den `health` konstruktionsbedingt nicht sehen kann: Die Spalte ist da, also meldet die Schema-Prüfung «present ✓», und die Zeile ist trotzdem leer. Genau so hat `sdk_language` überlebt.

  Der Marker (`_defaulted`) ist Buchhaltung für den Betreiber und landet nicht im YAML — ein Leck brächte einen unbekannten Schlüssel in jedes Profil und liesse `applies_when` beim nächsten Audit mit `UnknownFieldError` fallen. Ein Test hält das fest, ein zweiter prüft, dass das geschriebene Profil den Validator besteht: Ohne den driften Generator und Schema auseinander, und der Bruch zeigt sich erst mitten im Audit.
- `SKILL.md` §2.7 (neue Sektion, ohne Umnummerierung bestehender Anker), §1.1, §1.2, §2.4, §3.1, §3.3, Qualitätschecklist.
- **§5 Re-Audit-Auslöser um Punkt e) erweitert:** Die Migration eines Servers ist selbst ein Auslöser, auch ohne jede Katalogänderung — davor und danach wurde gegen teilweise verschiedene Katalogmengen gemessen.
- `docs/applies-when-dsl.md`: neue Sektion, warum die Baseline **nicht** Teil der DSL ist.
- `tests/test_notion_sync.py`: 7 Tests für die neue Spalte, drei Mutationen gegengeprüft (Feld aus `build_profile` entfernt, Leer-Erkennung ausgehängt, Default gedreht) — alle drei schlagen an.
- `tests/test_spec_baseline.py`: 29 Tests. Fünf Mutationen gegengeprüft — Baseline-Stufe ausgehängt, `unresolved` mit `mismatch` zusammengelegt, Vokabular geöffnet, Pflichtfeld auf optional, Typo-Gate entfernt. Alle fünf schlagen an.

**Nicht enthalten:** Die Migration der Server selbst. Dieser Katalog misst sie, er führt sie nicht durch.

### Hinzugefügt — `OPS-008`: Prüflogik in Workflow-Heredocs ist nicht nachweisbar

`OPS-005` fragt, ob ein Gate gelaufen ist. `OPS-006`, ob sein Urteil über die Zeit hält. `OPS-008` fragt das Vorgelagerte: **Lässt sich das Urteil überhaupt prüfen?** Ein `run: |` mit `python - <<'PY' … PY` ist ausführbarer Code an der einzigen Stelle im Repo, an der Code keine Tests haben kann — nicht importierbar, nicht mit Grenzfällen aufrufbar, nicht mutationstestbar.

Der Fundort ist dieses Repo. `render_description_issue.py` war zuerst ein Heredoc. Als Skript mit Tests fiel sofort auf, dass die naheliegende Zwei-Zustands-Logik ein offenes Issue geschlossen hätte, obwohl der Vergleich nie stattfand — in vier verschiedenen Eingaben. Im Heredoc wäre der Fehler ausgeliefert worden.

Die Grenze verläuft nicht bei der Zeilenzahl, sondern beim Urteilen: `echo` und ein Werkzeugaufruf dürfen bleiben, ein `if`, das über rot oder grün entscheidet, nicht. Der Check ist `advisory` und verlangt ausdrücklich die Gegenprobe in beide Richtungen — dass ein gefundener Guard sich nicht rot bekommen lässt, **und** dass reine `echo`-Schritte keinen Befund erzeugen.

`SKILL.md` §0.3 gilt damit auch für CI-Guards. Katalog: 97 → 98 Checks, `OPS` 7 → 8, `advisory` 3 → 4.

### Hinzugefügt — `tools/check_reported_numbers.py`: Herkunft von Zahlen

`build_report.py` zieht jede Zahl aus `summary.json`; der erzeugte Report kann nicht driften. Driften können die **handgeschriebenen** Zahlen — `SECURITY.md` des auditierten Repos, PR-Body, Tracker-Karte.

**Der Fall, der das erzwungen hat, ist nicht «Summe falsch».** Über diese Sitzung: vier Vorhersagen, zwei exakt, zwei falsch — eine davon in der *Zusammensetzung* falsch bei stimmender Summe. `30 pass / 4 partial / 2 fail` gegen ein gemessenes `30 / 5 / 1`; beides ergibt 36, der Satz las sich bestätigt, und das eine Finding, das von `fail` nach `partial` gewandert war, verschwand. Eine Prüfung, die nur das Total vergleicht, lässt das durch — dieses Werkzeug vergleicht je Status.

Findet es in einer Datei gar keine Angabe, ist das der Ausgang `ungeprüft` und kein Bestehen: meist hat sich ein Wortlaut geändert und das Muster greift ins Leere.

Dazu die Herkunftsregel in §4.1 — `gemessen` / `abgeleitet` / `übernommen`, und eine abgeleitete Zahl speist kein Gate — sowie zwei Zeilen in der Qualitätschecklist und die Anti-Patterns 13 und 14.

23 Tests. Fünf Mutationen gegengeprüft; **eine überlebte zunächst**: Das Entfernen der Whitespace-Normalisierung brach keinen Test, weil `\s+` den Umbruch zwischen Zahl und Wort ohnehin abdeckt. Wirksam wird sie erst innerhalb eines mehrwortigen Statusworts (`nicht verifiziert` trägt ein Literal-Leerzeichen). Der fehlende Fall ist nachgetragen, danach beisst auch diese Mutation. Ausserdem hat der Falschtreffer-Test einen echten Fehler gefunden: `Version 5 partial-release` las sich als «5 partial», weil ein Bindestrich die Wortgrenze erfüllt.


### Hinzugefügt — `SKILL.md` §4.1: negative Kontrolle für Ad-hoc-Messungen

§2.6 behandelt den Fall, dass ein Werkzeug **nichts** meldet: Hat es gesucht? Der neue Abschnitt behandelt den gefährlicheren Fall — das Werkzeug meldet **etwas**, das Ergebnis ist plausibel, und es misst trotzdem etwas anderes. Ein leeres Ergebnis macht misstrauisch, ein gefülltes nicht.

Die Regel gilt bewusst nicht den Checks im Katalog, sondern den **Wegwerf-Kommandos**, mit denen während Schritt 4 ein Sachverhalt festgestellt wird. Genau die speisen die Evidenz in die Findings, und genau die werden nie gegengeprüft. Der Katalog kennt die Gegenprobe längst; für die Kommandos des Auditors gab es sie nicht.

Zwei reale Fälle, beide in einer Sitzung, beide von der auditierenden Instanz selbst: ein `grep`-Muster, das nur `- uses:`-Zeilen traf und deshalb nahelegte, drei CI-Dateien täten nichts — sie haben 9 bis 11 Schritte; und ein `pip install` mit unterdrückter Ausgabe, dessen Fehlschlag dazu führte, dass ein Versionsvergleich zweimal unter derselben Version lief. Der erste hätte einen falschen Befund über drei fremde Repositories erzeugt und fiel nur auf, weil vor dem Berichten eine der Dateien gelesen wurde.

Drei Faustregeln statt einer Haltung: Ausgabe nie unterdrücken, deren Fehlschlag das Ergebnis verfälscht; nach dem Installieren oder Auschecken zurückfragen (`--version`, `git rev-parse HEAD`); und eine Null als Behauptung lesen — «0 Treffer» heisst entweder «nichts da» oder «Muster greift nicht», und ohne Gegenprobe sind die beiden ununterscheidbar.

**Bewusst kein Gate.** Über den Katalog gemessen führen 11 von 97 Checks eine Gegenprobe. Ein Guard, der bei 86 anschlägt, wird abgeschaltet — und die Zahl misst die Erwähnung, nicht die Praxis. Sie steht als Ausgangswert im Text, damit die Richtung sichtbar bleibt, und ist selbst mit negativer Kontrolle erhoben.

Verankert in der Qualitätschecklist (Schritt 4, zwei Zeilen) und als Anti-Pattern 12. `tests/test_negative_control.py` hält Abschnitt, Belege, Checklist-Zeilen und Anti-Pattern fest — 11 Tests, fünf Mutationen gegengeprüft, alle fünf schlagen an. Jede Prüfung scheitert auch, wenn ihr Muster ins Leere greift; die Testdatei wendet damit an, was sie einfordert.

### Geändert — `ARCH-014` blockiert jetzt: von `advisory` auf `enforced`

Der Check startete auf der Brücke, und die Zahlen gaben dem recht. Bei der Erhebung las **keiner von elf** Servern `Retry-After`, **keiner** streute seinen Backoff, und drei hatten überhaupt keine Retry-Schleife. Enforced am ersten Tag wäre ein rotes Portfolio gewesen — so werden Checks zurückgenommen statt übernommen.

Die Bedingung, unter der die Stufe zurückgestellt wurde, ist eingelöst: **Alle elf Server erfüllen den Check.** Damit hat er nichts mehr zu beweisen, indem er nicht blockiert. Der teure Fall ist ab jetzt nicht mehr der Rückstand, sondern der zwölfte Server, der ohne Politik dazukommt.

**Der Durchlauf hat den Check geschärft, nicht nur bestätigt.** Drei Befunde sind erst beim Übernehmen aufgefallen, und alle drei stehen jetzt in den Pass-Pattern:

- **Der Deckel muss *nach* dem Jittern greifen.** Das Pass-Pattern dieses Checks deckelte selbst davor — der Katalog hätte den Fehler gelehrt, den er prüfen soll. `min(hint, MAX)` und danach `* (0.5 + random())` lässt eine 20-s-Decke auf 30 s wachsen. Sechs Server hatten die Reihenfolge falsch, weil sie sich beim Lesen richtig anfühlt: erst begrenzen, dann streuen. Neu mit Ziehungstest, denn bei Zufall beweist ein einzelner Blick nichts.

- **Ein Gesamtbudget aus einem httpx-Timeout ist keines.** `httpx` begrenzt pro Operation, und sein Read-Timeout beginnt mit jedem Chunk von vorn — eine langsam tröpfelnde Antwort überdauert das Budget, ohne dass ein einzelner Read abläuft. Neu verlangt der Check eine Wanduhr-Deadline (`asyncio.timeout` / `asyncio.wait_for`) **und** einen Test ohne Fake-Uhr: Eine Uhr, die nur beim Schlafen vorrückt, kann eine Zusicherung über echte Zeit nicht widerlegen. Genau dieser blinde Fleck liess den Fehler durch sechs Server reisen.

- **Netzwerkfehler sind der Fall, für den man den Retry baut.** Ein Server wiederholte nur Status-Codes: 503 bekam drei Versuche, eine abgelehnte Verbindung aus demselben Ausfall keinen. Der Retry sah vorhanden aus und liess den häufigsten Fall ungedeckt — die Asymmetrie hinter dem Vorfall, der diesen Check ausgelöst hat. Modus 1 hat dafür jetzt einen eigenen Griff.

Damit sind drei Checks `advisory` (`OPS-005`, `OPS-006`, `OPS-007`) und `ARCH-014` reiht sich bei `DEP-001`, `DRIFT-006` und `OBS-007` ein, die dieselbe Brücke überquert haben.
### Behoben — ein zu breites Pass-Kriterium in `DRIFT-003`, und die Gegenrichtung des Advisory-Wächters

**Das mit v1.7.0 hinzugekommene Pass-Kriterium in `DRIFT-003` war unbedingt formuliert.** Es verlangte, dass Regex-Prüfmuster ihre Metazeichen maskieren — ohne Ausnahme. Ein Test mit `match=r"timeout|unavailable"` meint das Metazeichen aber absichtlich; nach dem Wortlaut wäre er ein Verstoss, und weil `DRIFT-003` `enforced`, `high` und `always` ist, ein blockierender.

Das Kriterium gilt jetzt für Muster, die **wörtlich gemeint** sind. Ein beabsichtigtes Metazeichen ist ausdrücklich kein Befund — es muss aber als Absicht erkennbar sein und nicht bloss übrig geblieben. Der Prosa-Teil von Modus 3 sagte das bereits («Jeder Treffer ist zu prüfen, nicht automatisch ein Befund»); die Pass-Kriterien, die das Verdikt tragen, sagten es nicht, und sie tragen es. Neu dazu ein Anti-Pattern für die Gegenrichtung: `re.escape` pauschal über ein absichtlich gemeintes Muster gelegt, womit aus `timeout|unavailable` eine Zeichenkette wird.

**`TestReadmesNameTheAdvisorySet` prüfte nur eine Richtung.** Der mit v1.7.0 eingezogene Wächter stellt sicher, dass jeder Check, den der Katalog als `advisory` führt, im README-Satz genannt wird — und dass das Zahlwort stimmt. Was er nicht prüfte: ob der Satz einen Check nennt, den der Katalog **nicht mehr** auf der Brücke führt. Eine Promotion auf `enforced` ist genau der Vorgang, bei dem dieser Satz zu lang wird, und das Zahlwort fängt es nur, solange auch die Länge auffällt.

Neu `test_no_promoted_check_is_still_listed`. Der Satz nennt hinter dem Punkt bewusst auch die bereits promovierten Checks — geprüft wird deshalb nur der Teil davor.

Beide Punkte stammen aus dem automatisierten Review zu `#80`; der dritte Befund von dort (der Advisory-Satz nannte drei Checks statt vier) war bei v1.7.0 bereits behoben.

## [v1.7.0] — 2026-08-03 — Woran ein Lauf hängt, und was ein Report nicht behaupten darf

**Ein neuer Check** (`OPS-007`) — der Katalog wächst von 96 auf **97 in zwölf Kategorien**, 700 Tests. Dazu je eine neue Ausprägung in `OPS-006` und `DRIFT-003`, und eine Präzisierung an `ARCH-011`.

Der Rest dieses Release stammt nicht aus dem Katalog, sondern aus dem Werkzeug darunter — und alle Punkte teilen eine Form. Die Prüflogik war jedes Mal in Ordnung. Falsch war, **was zwischen zwei Läufen transportiert wurde und was ein Report zu behaupten bereit war, ohne es gemessen zu haben.**

**Woran ein Lauf hängt.** `catalog_hash` hielt bisher fest, *womit* gemessen wurde; *woran*, hielt nichts fest. `audit_init.py init --target-repo` schreibt jetzt die HEAD-Revision des auditierten Repos, und das Pflicht-Gate prüft sie am Ende erneut. Ein Commit, der mitten im Lauf landet, teilt den Report sonst unbemerkt: Die Checks davor beschreiben einen Baum, die danach einen anderen, und die Mischung wird als ein Urteil präsentiert.

**Was ein Report nicht behaupten darf.** Drei Verweigerungen, dieselbe Regel:

- Weicht der Katalog-Stand vom Vorlauf ab, wird der Verlaufsvergleich **verweigert** statt korrigiert. «30 pass / 4 fail / 2 partial → x/y/z» wäre über 36 gegen 54 Checks geschrieben worden, und jede Zahl wäre als Bewegung im Server gelesen worden.
- Ein Vergleich, dessen beide Seiten leer parsen, meldet nicht mehr «identisch». Er hat recht in der Arithmetik und unrecht in allem übrigen.
- Ein Check, der sich nicht feststellen liess, hat mit `not_verified` endlich einen Status. `OPS-004` verlangte ihn, seit der Check geschrieben wurde, während das Schema den Wert zurückwies — wer die Regel befolgen wollte, bekam einen Fehler und trug `pass` ein. Eine Regel, deren Einhaltung das Werkzeug unmöglich macht, ist keine strenge Regel; sie ist eine Regel, die sich in ihr Gegenteil auflöst.

**Kein Re-Audit-Auslöser nach §5.** `OPS-007` startet `advisory`; damit sind vier Checks advisory: `ARCH-014`, `OPS-005`, `OPS-006`, `OPS-007`. Die Erweiterungen an `OPS-006` und `DRIFT-003` heben keine Severity an und dehnen kein `applies_when`. Die Präzisierung an `ARCH-011` ist enger als der bisherige Wortlaut — ein Audit, das eine Abweichung allein wegen einer Begründung in `SECURITY.md` bestanden hat, würde heute anders ausfallen; wer `ARCH-011` in einem laufenden Audit auf `pass` stehen hat, sieht dort noch einmal nach.

**Nicht dabei:** `not_verified` blockiert keine Freigabe. Ein unbeantwortbarer Check ist kein fehlgeschlagener — er steht neben dem Urteil, nicht darin.

### Ergänzt — `OPS-007`, und zwei Ausprägungen, die kein neuer Check sein durften

**Ein neuer Check** (`OPS-007`) — der Katalog wächst von 96 auf **97 in zwölf Kategorien**. Dazu je eine neue Ausprägung in `OPS-006` und `DRIFT-003`.

Der Anlass war eine Liste von vier Kandidaten, abgeleitet aus einem Arbeitstag an sechs Repos. Nach der Prüfung nach §2.5 («Reichweite vor neuer Regel») blieb genau **einer** davon ein neuer Check:

| Kandidat | Ausgang |
| --- | --- |
| Dokumentierte Befehle vs. behauptete Plattformen | **neuer Check** `OPS-007` — kein bestehender Check stellt die Frage |
| Toolchain-Version an zwei Orten | **Ausprägung von `OPS-006`** — der Check deckte das Pinnen ab, nicht den zweiten Pin |
| Prüfmuster schwächer als sein Wortlaut | **Ausprägung von `DRIFT-003`** — dieselbe Klasse, anderer Mechanismus |
| Unterbrochene Fehlerkette (`raise … from`) | **verworfen** — `OBS-007` verlangt es bereits, in Verification und Pass-Kriterien |

Der vierte Fall ist der lehrreichste: Der Befund war real (eine `TrackerError` in `tools/tracker_sync.py`, die ihre Ursache verdeckte), aber er war die **Verletzung eines bestehenden Checks**, nicht seine Lücke. Ein Katalog, der per Reflex wächst, hätte hier einen zweiten Check bekommen, der dasselbe misst — genau der Fall, vor dem §2.5 warnt.

#### `OPS-007` — eine Anleitung, die niemand ausführt, ist ungetesteter Code

`OPS-005` fragt, ob ein Check gelaufen ist. `OPS-006` fragt, ob sein Urteil hält. `OPS-007` fragt nach dem Teil des Repos, den **überhaupt nichts ausführt**: die Befehle in README und `CONTRIBUTING`.

Der Fundort ist dieses Repo. `#70` führte in beide READMEs ein:

```bash
pip install pre-commit && pre-commit install
```

Die Testmatrix in `test.yml` fährt `windows-latest`, der Quickstart trägt einen eigenen `powershell`-Block — die Windows-Zusage ist also ausgesprochen. In PowerShell 5.1 ist `&&` ein Syntaxfehler. Die CI blieb grün, weil sie den Befehl nie ausführt, auch nicht im Windows-Feld. Aufgefallen ist es erst, als jemand beiläufig sagte, er arbeite in PowerShell; behoben in `#71`.

`swiss-snb-mcp` bekam denselben Hook am selben Tag und war unauffällig — seine Anleitung stand von Anfang an auf zwei Zeilen. Nicht aus Absicht: Es hat keine Windows-Matrix, niemand hatte die Frage gestellt. Plattformtauglichkeit war dort Zufall, und ein Zufall besteht den Check nur, solange er anhält.

`medium`, `adoption: advisory`, `applies_when: always`. Advisory, weil absehbar viele Repos eine Plattform beiläufig behaupten; der Check meldet, bis ein Portfolio-Durchlauf zeigt, ob er richtig geschnitten ist. Damit stehen vier Checks auf der Brücke (`ARCH-014`, `OPS-005`, `OPS-006`, `OPS-007`).

Gegengeprüft mit der eigenen Verification: Die Suche aus Modus 2, gegen den realen Vorzustand von `#70` gehalten, findet die Zeile; gegen den heutigen Stand gehalten, findet sie nichts.

#### `OPS-006`, vierte Ausprägung — der zweite Pin

`OPS-006` verlangt, die Werkzeugversion dort zu pinnen, wo die CI sie installiert. Das löst die erste Ausprägung und erzeugt beim nächsten Schritt eine neue: Wer den Formatcheck lokal vorzieht, legt einen Pre-Commit-Hook an, und der pinnt dasselbe Werkzeug ein zweites Mal.

Laufen die beiden auseinander, formatiert der Hook nach der einen und die CI prüft nach der anderen Version — der Hook meldet grün, die CI wird rot. Abgesichert war das in beiden betroffenen Repos durch einen Kommentar, der darum bittet, sie zusammen zu bumpen. Bitten ist keine Prüfung; dieselbe Bauart wie `OPS-005`.

Neu: `Modus 3` (beide Pins gegeneinander halten, mit Gegenprobe), drei Pass-Kriterien, zwei Anti-Patterns. Die Verallgemeinerung gilt über Ruff hinaus — CI und Devcontainer, CI und `Makefile`.

#### `DRIFT-003`, dritte Ausprägung — das Prüfmuster ist schwächer als sein Wortlaut

Die bisherigen zwei Ausprägungen sitzen im Inhalt der Assertion. Die dritte sitzt in ihrer Sprache:

```python
with pytest.raises(ReleaseError, match="summary.json not found"):
```

Der Punkt ist ein Metazeichen. Das Muster passt auch auf `summaryXjson not found`. Wer die Zeile liest, liest einen Dateinamen; ausgeführt wird eine Zeichenklasse. Gefunden wurde der Fall in diesem Repo beim Anheben des Lint-Regelsatzes (`RUF043`) — nicht bei einer Testdurchsicht, weil er sich nicht schwach liest.

Neu: `Modus 3` (Regex-Argumente mit unmaskierten Metazeichen, mit Gegenprobe gegen die Zeichenkette, die abgelehnt werden soll), zwei Pass-Kriterien, ein Anti-Pattern, ein Remediation-Schritt.

**Kein Re-Audit-Auslöser nach §5** für die beiden Erweiterungen: keine Severity angehoben, keine `applies_when` erweitert. `OPS-007` ist als neuer Check der übliche Fall — bestehende Audits bleiben gültig, beim nächsten Audit gilt der neue Katalog.

### Hinzugefügt — die Anker, an denen ein Lauf hängt: Ziel-Revision und Katalog-Epoche

Zwei Zahlen machen ein Audit reproduzierbar, und bisher stand nur eine davon fest. `catalog_hash` hielt fest, **womit** gemessen wurde; **woran** gemessen wurde, hielt nichts fest.

**Die Ziel-Revision.** `audit_init.py init --target-repo <repo>` schreibt `target_sha`, `target_dirty`, `target_branch` und `target_repo` in die `audit-meta.json`. Am Ende des Laufs prüft `audit_init.py verify-target <audit_dir>` erneut, und dieselbe Prüfung läuft im Pflicht-Gate `aggregate_results.py validate`. Ohne sie teilt ein Commit, der mitten im Audit landet, den Report unbemerkt: Die Checks vor ihm beschreiben einen Baum, die danach einen anderen, und der Report präsentiert die Mischung als ein Urteil. Ein Audit, dessen Ziel sich während des Laufs bewegt, ist kein Audit — es ist eine Aussage über keine bestimmte Revision.

`target_dirty` steht daneben, weil ein sauberer SHA über einem verschmutzten Working-Tree einen Baum beschreibt, den es nur auf einer Maschine gibt. Ein Tree, der beim Start sauber war und am Ende nicht mehr, zählt als bewegt.

Das Gate ist bewusst abgestuft: **bewegt** ist ein hard fail, **nicht aufgezeichnet** eine Warnung. Ein hard fail auf Läufe, die vor `--target-repo` initialisiert wurden, hätte nur beigebracht, `--skip-target-check` reflexhaft zu setzen — und damit auch den Fall abgeschaltet, auf den es ankommt. Jede Lage landet als `target.status` im Gate-Report; eine Warnung, die nur nach stderr geht, ist beim Lesen des Run-Verzeichnisses verschwunden.

**Die Katalog-Epoche.** `aggregate_results.py aggregate --previous audits/<vorlauf>/` schreibt einen `catalog_epoch`-Block, und bei abweichendem `catalog_hash` verweigert `build_report.py` den Verlaufsvergleich: keine gegenübergestellten Status-Zahlen, nur beide Hashes, beide Check-Anzahlen und der Grund.

Der Anlass war konkret. «30 pass / 4 fail / 2 partial → x/y/z» wäre über **36 gegen 54 Checks** geschrieben worden, und jede Zahl wäre als Bewegung im Server gelesen worden. Zwei Audits desselben Servers sind nur dann ein Trend, wenn sie mit demselben Massstab gemessen wurden. Der Vergleich wird deshalb nicht normalisiert, sondern verweigert: Es gibt keine richtige Art, eine über einen Katalog gezählte Zahl von einer über einen anderen gezählten abzuziehen, und eine Fussnote überlebt das erste Zitieren nicht. Die Verweigerung muss das sichtbare Artefakt sein.

Ein **unbekannter** Hash auf einer der beiden Seiten gilt ebenfalls als nicht vergleichbar. Nicht zu wissen, ob sich der Massstab geändert hat, ist nicht dasselbe wie zu wissen, dass er gleich geblieben ist.

Nebenbei: `--checks-dir` schreibt jetzt den Hash des Katalogs, der **tatsächlich auf der Platte liegt**, und warnt bei Abweichung vom aufgezeichneten. Dieselbe Fehlerklasse wie eine wandernde Ziel-Revision, eine Ebene höher — diesmal hat sich nicht das Gemessene bewegt, sondern das Messgerät.

### Hinzugefügt — Status `not_verified`, weil «nicht geprüft» sonst als `pass` landet

`OPS-004` verlangt diesen Status, seit der Check geschrieben wurde: «ein `pass` beruht auf einem positiven Beleg, nicht auf der Abwesenheit eines Negativbelegs; sonst `not_verified`». Das Schema in `tools/aggregate_results.py` kannte den Wert nicht. Wer die Regel befolgen wollte, bekam einen Schema-Fehler und trug am Ende `pass` ein — genau das Ergebnis, das `OPS-004` verbietet. **Eine Regel, deren Einhaltung das Werkzeug unmöglich macht, ist keine strenge Regel; sie ist eine Regel, die sich in ihr Gegenteil auflöst.**

`not_verified` ist jetzt ein Status mit eigenem Zähler: eigene Spalte in der Applicability-Tabelle, eigene Liste `not_verified_findings` in `summary.json`, eigene Nennung in der Executive Summary und in der Release-Notiz. Er blockiert kein Release — ein unbeantwortbarer Check ist kein fehlgeschlagener — steht aber neben dem Urteil statt darin, samt Zusatz am Flag («YES (über 3 nicht verifizierte Checks)»). Ein grünes Urteil über eine grosse unverifizierte Menge ist eine andere Behauptung als ein grünes Urteil über keine.

Abgrenzung zu `todo`: `todo` heisst *noch nicht angeschaut*, `not_verified` heisst *angeschaut und ohne Ergebnis geblieben*. Unter der Policy `needs-attention` erzeugt er ein Finding-Dokument, unter den beiden anderen nicht.

**Zwei weitere Checks litten unbemerkt an derselben Lücke.** Ein neuer Test hält den ganzen Katalog gegen `VALID_STATUSES` und fand `IDENT-001` und `DRIFT-006`, die den Status als `unverified` schrieben — dieselbe Sache in zweiter Schreibweise. `IDENT-001` bildete beide betroffenen Exit-Codes auf `todo` ab, weil ihm nichts Besseres zur Verfügung stand: Eine Distribution, die sich nicht installieren liess, ist nicht «noch nicht angeschaut». Beide Checks sind auf die eine Schreibweise vereinheitlicht und die Zuordnung korrigiert. Zwei Schreibweisen desselben Status sind genau der Weg, auf dem «nicht verifiziert» dreimal verschieden abgelegt wird.

### Hinzugefügt — `tools/compare_guard.py`: ein Vergleich über eine Leermenge ist kein Vergleich

Ein Applicability-Diff zwischen zwei Läufen meldete **«0 == 0, identisch»** und wurde geglaubt. Beide Seiten hatten wegen eines falschen Pfads nichts geparst; der Helfer zog eine leere Menge von der anderen ab und fand keinen Unterschied. Er hatte in der Arithmetik recht und in allem übrigen unrecht: Die beiden Läufe *waren* verschieden, es hatte nur niemand hingesehen.

Das ist schlimmer als gar kein Vergleich. Ohne Helfer bleibt die Frage offen und wird irgendwann beantwortet; mit ihm schliesst eine grüne Zeile die Frage mit Belegen, die nie erhoben wurden — dieselbe Fehlerklasse, die `OPS-005` für nie gelaufene Checks und `FID-003` für eine vom Server gedeutete Leermenge benennt. Ein leerer Input ist kein Befund von Gleichheit, sondern das Fehlen einer Beobachtung.

Alle Vergleichs-Helfer laufen jetzt über `require_non_empty` / `diff_sets`. Der Guard ist absichtlich stumpf: Er unterscheidet nicht zwischen «legitim leer» und «versehentlich leer», weil der Helfer das nicht kann — und der Auditor, der der ersten Fassung glaubte, konnte es auch nicht. Wo eine leere Seite die erwartete Antwort ist, gibt es `--allow-empty`; als Flag und nicht als stille Toleranz, damit die Entscheidung eine Spur hinterlässt.

Angewandt an drei Stellen:

- **Neu: `eval_applicability.py diff <alt> <neu>`** — der Vergleich, der von Hand schiefging, jetzt einmal geschrieben. Er trennt dabei zwei Dinge, die eine reine Anwendbarkeits-Differenz gleich aussehen lässt: welche Checks überhaupt **ausgewertet** wurden (der Katalog hat sich geändert) und welche **anwendbar** waren (das Profil hat sich geändert). Nimmt gespeicherte Auswertungen entgegen, weil der Katalog-Stand des Vorlaufs vielleicht nicht mehr auf der Platte liegt. Exit 1 bei Unterschied, damit er als Gate taugt.
- **`carry_forward.py`** verweigert einen Lauf, in dem *keine* Quelle ein brauchbares Dokument enthält. Das ist die zweite der beiden realen Übertrags-Pannen: Der Quell-Lauf war falsch gewählt, es gab nichts zu übernehmen, und der Schritt meldete ein sauberes «0 carried», während jede Findung undokumentiert blieb. Ein Verzeichnis, das ein gültiger Pfad, aber der falsche Lauf ist, sieht exakt aus wie ein Lauf, aus dem nichts mehr zu holen ist.
- **Die Katalog-Epoche** vergleicht nicht gegen einen Vorlauf mit null ausgewerteten Checks.

### Präzisiert — `ARCH-011`: `SECURITY.md` ist kein README

Das Kriterium verlangte, Abweichungen vom Standard-Layout seien «im README begründet», ohne zu sagen, welche Dateien das *nicht* erfüllen. In einem realen Audit stand die Begründung in `SECURITY.md` und wurde zuerst als bestanden abgelegt.

Jetzt steht dort, dass `README.md` oder `README.de.md` zählen und `SECURITY.md`, `CONTRIBUTING.md`, `docs/`, ein Issue oder eine Commit-Message nicht — auch dann nicht, wenn die Begründung dort inhaltlich vollständig ist. Der Grund ist der Zweck des Kriteriums: Wer die Struktur nicht wiedererkennt, schaut ins README, dorthin, wo die Abweichung ihm begegnet. Eine Begründung in `SECURITY.md` erreicht nur, wer ohnehin nach Sicherheitsthemen sucht.

### Hinzugefügt — der Description-Guard bekommt einen Adressaten

`repo-description` war über **sechs aufeinanderfolgende Merges rot** (seit PR #68) und wurde nie beantwortet. Der Check war dabei die ganze Zeit korrekt: Der Katalog hat 96 Checks, die Repo-Description nennt 93. Gefehlt hat nicht die Prüfung, sondern der Empfänger — ein Guard, der auf `push: main` läuft, meldet an niemanden, weil ein roter Push-Lauf in keinem Pull Request auftaucht und die Job-Summary nur sieht, wer den Lauf öffnet.

Der Workflow legt bei Drift jetzt ein Issue an oder aktualisiert es und **schliesst es selbst**, sobald die Description wieder stimmt. Ohne das Schliessen wäre es Dauergemecker und nach zwei Wochen abgeschaltet.

`tools/render_description_issue.py` trennt drei Zustände statt zwei. Die naheliegende Form — «Body geschrieben → Issue auf, kein Body → Issue zu» — ist falsch, und das hat erst die Messung gezeigt: `result.json` kann fehlen, leer, kaputt oder `description: null` sein, wenn der Abruf scheiterte. Alle vier erzeugen keinen Body und hätten ein offenes Issue geschlossen, gestützt auf einen Vergleich, der nie stattgefunden hat. Ein Check, der nicht gelaufen ist, ist kein Bestehen (§2.6) — `unchecked` fasst deshalb nichts an. 18 Tests, drei Mutationen gegengeprüft, alle drei schlagen an.

### Hinzugefügt — `SKILL.md` §0.5: Platzhalter in spitzen Klammern

Ein PR-Body mit «suchte `findings/<ID>.md`, während der Lauf `<ID>-<slug>.md` benannt hatte» kommt als «suchte `findings/.md`, während der Lauf `-.md` benannt hatte» an. Backticks schützen nicht. In PR #79 zweimal reproduziert — beim Anlegen und beim Korrekturversuch mit denselben Klammern.

Bösartig ist der Fall, weil das Ergebnis plausibel bleibt: `findings/.md` sieht nach einem Dateinamen aus, nicht nach einem Fehler. Ein Text über den Unterschied zweier Schreibweisen wurde zu einem Text, der beide gleich nennt — ohne Meldung, ohne rotes Gate. Dieselbe Mechanik trifft die Template-Überschrift `## Finding: <CHECK-ID> — <CHECK-TITLE>`.

Wo die Umwandlung passiert, ist **nicht** belegt und steht deshalb als Vermutung im Text, nicht als Regel: Der gespeicherte Body escaped auch Apostrophe zu `&#39;`, was GitHub in Bodies nicht tut — der Verlust entsteht also vermutlich in der Werkzeugschicht des Agenten, nicht bei GitHub. Die Regel gilt darum für den Agentenpfad, für den sie gemessen ist.

### Hinzugefügt — `tools/carry_forward.py`

Übernimmt unveränderte Finding-Dokumente aus früheren Audit-Läufen. Bisher war das ein Handgriff, und er ist zweimal schiefgegangen.

Beim ersten Mal suchte der handgeschriebene Übertrag `findings/<ID>.md`, während der Quell-Lauf `<ID>-<slug>.md` benannt hatte. Er fand nichts, schrieb einen leeren Platzhalter, füllte ihn nie — 16 Findings über zwei Läufe als Null-Byte-Dateien, vom Validation-Gate durchgewinkt. Beim zweiten Mal war der Quell-Lauf falsch gewählt, mit demselben Ergebnis.

Der Helfer garantiert fünf Dinge:

- **Beide Namensformen lösen auf.** `<ID>.md` und `<ID>-<slug>.md` sind dieselbe Findung.
- **Eine leere Quelle ist keine Quelle.** Der Rückstand genau dieses Bugs wird übersprungen, nicht weitergereicht.
- **Es wird nie etwas Leeres geschrieben.** Der Fehlermodus lässt sich vom Werkzeug, das ihn behebt, nicht wieder einführen.
- **Handgeschriebenes im Ziel gewinnt.** Nur leere Stubs werden ersetzt — und zwar an Ort und Stelle, nicht durch eine zweite Datei daneben.
- **Eine fehlende Quelle ist laut.** Exit 1 mit den betroffenen IDs.

Beim Gegenprüfen an dem real kaputten Lauf fiel eine zweite Ebene auf: die erste Fassung reparierte die Abdeckung und liess zwölf Null-Byte-Dateien neben den befüllten liegen. Das Gate war zufrieden, weil es je ID die substantiellste Datei nimmt — der Müll war für es unsichtbar. Ein Werkzeug, das ein Artefakt repariert, darf es nicht schmutzig hinterlassen; der Stub wird jetzt überschrieben statt ergänzt.

21 Tests, davon zwei nach den realen Fehlern benannt.

**Die allgemeine Regel dahinter**, jetzt auch in `SKILL.md` §5.0: Was zweimal von Hand gemacht wurde, wird ein Skript. Alle vier realen Fehler dieser Methodik lagen nicht in der Prüflogik, sondern im Transport von Zustand zwischen Läufen.

### Ergänzt — `OPS-006`, und was ein Rollout über 32 Repos über Gates lehrt

**Ein neuer Check** (`OPS-006`) — der Katalog wächst von 95 auf **96 in zwölf Kategorien**. Dazu zwei Erweiterungen an `OPS-005` und ein neuer Abschnitt in `SKILL.md`. Alles stammt aus einem einzigen Vorgang: dem Ausrollen eines Formatgates über 32 Portfolio-Repos, das nebenbei 112 angesammelte Lint-Verstösse und 205 unformatierte Dateien sichtbar machte.

**`OPS-006` — das Urteil eines Gates ist reproduzierbar.** `OPS-005` fragt, ob ein Check gelaufen ist; `OPS-006` fragt, ob sein Urteil morgen dasselbe wäre. Drei Ausprägungen, zwei davon eigene Fehler beim Ausrollen:

- 29 der 32 Repos deklarierten `ruff>=0.4.0` ohne obere Grenze. Solange nur `check` lief, war das erträglich — ein `format --check` ohne Pin hätte beim nächsten Upstream-Release **portfolioweit gleichzeitig** den Merge-Pfad blockiert, an unberührtem Code.
- Zwei ruff-Binaries im `PATH`: Das ältere verdeckte das, welches die CI installiert. Derselbe Befehl im selben Klon zählte je nach Binary 17 oder 56 Dateien; eine lokal grüne Prüfung belegte nichts.
- Eine Zählung per `grep -c "^Would reformat"` traf unter der neueren Version nie mehr zu und meldete überall sauber `0`. Die daraus abgeleitete Aussage «alle 32 Repos sind bereits formatgerecht» war falsch — es waren 205 Dateien. Ein Zählfehler, der Null meldet, sieht nicht nach einem Fehler aus.

Startet `advisory`. Damit sind drei Checks `advisory`: `ARCH-014`, `OPS-005` und `OPS-006`.

**`OPS-005` bekommt eine sechste Ausprägung** — der Geltungsbereich der geprüften *Pfade*, als Gegenstück zur fünften, die den Geltungsbereich der *Konfiguration* betrifft. Fast alle Repos linteten nur `src/`. Bei der Ausweitung kamen in fünf Repos 112 Verstösse hoch, die nie jemand gemeldet hatte. Unangenehm daran ist vor allem `scripts/`: Dort liegen die Prüfskripte, die in der CI der übrigen Gates laufen — die Durchsetzer waren selbst ungeprüft. Zwei Sonderformen kamen dazu: ein Repo mit vollständigem Regelsatz in `pyproject.toml`, den kein Workflow aufrief, und eines, das seinen Formatcheck als Kommentar stillgelegt hatte («vorerst deaktiviert, Refactoring ausstehend») — eine bekannte Lücke ohne Termin und ohne Eintrag.

**`SKILL.md`, Portfolio-Hygiene: ein mechanischer Eingriff braucht einen mechanischen Nachweis.** Wer 205 Dateien umformatiert, kann das Ergebnis nicht lesen. Der Abschnitt beschreibt zwei billige, harte Prüfungen — AST-Vergleich für Formatierung, Vergleich der String-Literale für Umbenennungen — und wann sie anschlagen. Beide haben es in diesem Rollout getan: Der AST-Vergleich fand zwei Docstrings, bei denen `ruff format` den Stringinhalt ändert (vier Anführungszeichen am Anfang), und die Literal-Prüfung verhinderte, dass eine Umbenennung von `S` ein Literal `'[S'` verfälscht. Dazu drei Eigenschaften, die erst beim Ausrollen sichtbar werden, darunter: Sobald ein Formatgate steht, prüft die CI den Merge-Commit — ein offener Pull Request kann rot werden, ohne dass sich an ihm etwas ändert. Das traf zwei von 27 offenen Pull Requests.

**Korrektur an v1.6.0.** Der Eintrag zur fünften Ausprägung von `OPS-005` behauptete, die auslösende Fehlermeldung habe eine Datei genannt, in der das Symbol nicht vorkam. Das war falsch und ist mit [#77](https://github.com/malkreide/mcp-audit-skill/pull/77) entfernt: Der Lauf stammte aus `lobbywatch-mcp` selbst und benannte Datei, Zeile und Symbol korrekt. Beide Belege für die gegenteilige Annahme trugen nicht — eine Dateizählung, die eine ältere ruff-Version widerspiegelte, und eine `git log --all -S`-Suche, die überschriebene Historie eines gelöschten Branches nicht sehen kann. Ursache, Mechanismus und die abgeleitete Regel sind vom Irrtum nicht berührt.

## [v1.6.0] — 2026-08-02 — Zwei Befunde aus dem Durchlauf, und eine Kette die man findet

**Zwei neue Checks** (`ARCH-014`, `OBS-007`) — der Katalog wächst von 93 auf **95 in zwölf Kategorien**, 469 Tests. Beide stammen nicht aus einem einzelnen Vorfall, sondern aus dem Blick über zehn Server gleichzeitig: Acht von ihnen retryen, keiner liest `Retry-After` oder streut seinen Backoff (`ARCH-014`); und zwei von acht packen die ursprüngliche Exception so ein, dass nach aussen sauber maskiert und nach innen nichts mehr übrig ist (`OBS-007`). Was ein Review pro Repo nicht sieht, weil in jedem einzelnen nichts falsch aussieht.

Daneben wird die Familie als Gruppe auffindbar. Die fünf Repos verwiesen in ihren READMEs seit je aufeinander, auf GitHub war die Schnittmenge ihrer Topics **leer** — sichtbar also nur für den, der ohnehin schon eines offen hatte. Jetzt tragen sie ein gemeinsames Topic, die Mitgliedschaft steht an einer Stelle (`docs/quality-chain.json`), ein wöchentlicher Guard prüft sie, und die Kette steht neben den READMEs auch in `SKILL.md` — der Datei, die das Modell beim Audit tatsächlich bekommt.

**Re-Audit:** Die Promotion von `OBS-007` auf `enforced` fällt unter den neuen Auslöser d) aus §5 der Katalog-Versionierung — sie kippt ein Verdikt, ohne dass sich ein Feld ändert, das die Regel las. `ARCH-014` startet `advisory` und blockiert nicht. Damit sind weiterhin genau zwei Checks `advisory`: `ARCH-014` und `OPS-005`.

### Behoben — `tools/check_ruff_pin.py` war selbst nicht breitenunabhängig

Nachgereichter Eintrag zu [#73](https://github.com/malkreide/mcp-audit-skill/pull/73). Der Guard, der Pin-Drift zwischen `lint.yml` und `.pre-commit-config.yaml` verhindert, verstiess selbst gegen die Regel, die `OPS-005` mit [#72](https://github.com/malkreide/mcp-audit-skill/pull/72) als fünfte Ausprägung aufgenommen hat.

Er entstand in [#70](https://github.com/malkreide/mcp-audit-skill/pull/70) und ist ausdrücklich zum Kopieren gedacht. Die Gegenprobe über die vier Portfolio-Breiten fiel jedoch nie:

| `line-length` | `ruff format --check` |
| --- | --- |
| 88 (dieses Repo, ruff-Default) | unverändert |
| 100 | unverändert |
| **110** | würde umformatieren |
| **120** | würde umformatieren |

Ab Breite 110 zieht `ruff format` zwei Ausdrücke in `compare()` zusammen, die bei 88 mehrzeilig bleiben. Hier war die Datei grün — in einem der zwei 110er- oder fünf 120er-Repos wäre die Kopie beim ersten `ruff format --check` rot gewesen. Genau der Fall, den `OPS-005` beschreibt, im Werkzeug, das gegen dieselbe Klasse von Drift antritt.

Behoben nach den zwei Regeln der kanonischen `check_version_sync.py`, die jetzt auch im Docstring dieser Datei stehen: keine Zeile über 88 Zeichen, keine impliziten String-Verkettungen über mehrere Zeilen ausser in Aufrufen mit Magic Trailing Comma. `LINT_WORKFLOW.as_posix()` und `PRECOMMIT_CONFIG.as_posix()` stehen dafür einmal als lokale Variablen am Anfang von `compare()`.

Der Eintrag fehlte in #73, weil #72 zeitgleich in dieselbe `[Unreleased]`-Sektion schrieb und ein zweiter Eintrag dort einen Konflikt erzeugt hätte — ausgerechnet in dem PR, der die Regel formuliert.

### Ergänzt — Qualitätsketten-Guard: die fünf Repos als Gruppe erkennbar

Die fünf Repos verweisen in ihren READMEs seit je aufeinander. Auf GitHub taten sie es nicht: Die Schnittmenge der Topics über alle fünf war **leer**. `mcp-continuous-auditor` trug überhaupt keine Topics, die vier Skills benutzten zwei Vokabulare (`claude-skill` gegen `claude-skills`), und eine Homepage hatte eines von fünf. Damit war die Zusammengehörigkeit genau dort unsichtbar, wo sie jemand findet, der nicht schon eines der Repos offen hat — in der Suche.

Dasselbe Muster wie bei `check_repo_description.py`, und aus demselben Grund: Metadaten ausserhalb der Arbeitskopie erreicht kein Test, also driften sie.

- **`docs/quality-chain.json`** — die Mitgliedschaft steht an einer Stelle: gemeinsames Topic, gemeinsame Homepage, fünf Mitglieder mit Phase und Leitfrage in beiden Sprachen.
- **`tools/check_quality_chain.py`** — prüft Topic, Homepage und Description aller fünf gegen das Manifest und druckt die fertigen `gh`-Kommandos. Er **schreibt nicht**: Topics zu setzen braucht ein Token mit Administrationsrechten, und Repo-Metadaten zu ändern gehört einem Menschen. Zwei Eigenschaften wiegen schwerer als die Einzelfälle — ein fehlendes Feld in der API-Antwort ist `UNVERIFIED` und nicht «keine Topics» (die Trennung, die `FID-006` verlangt), und eine nicht erreichbare API endet mit 1 statt mit «stimmt» (`DRIFT-003`).
- **`.github/workflows/quality-chain.yml`** — montags 06:41 UTC, versetzt zu `repo-description.yml` (06:23), damit sich die beiden nicht dasselbe Rate-Limit teilen. Bewusst nicht bei `pull_request`: Die Korrektur ist erst nach dem Merge möglich, ein PR-Gate bestrafte das falsche Ereignis.
- **`docs/hub-readme.md`** — Entwurf für ein optionales Hub-Repo `mcp-quality-chain`. Nötig ist es nicht: `github.com/topics/mcp-quality-chain` listet die fünf von selbst, sobald das Topic gesetzt ist.
- **28 Tests** in `tests/test_quality_chain.py`, davon acht allein auf der Eigenschaft, dass ein fehlendes Feld weder als Befund erfunden noch als Bestehen gelesen wird.

Der Guard läuft nur hier, prüft aber alle fünf Mitglieder — die vier Schwester-Repos brauchen dafür nichts.

### Ergänzt — die Kette steht jetzt auch in `SKILL.md`, nicht nur in den READMEs

Die Umbenennung darunter hat die Tabelle in beiden READMEs erneuert. `SKILL.md` nannte die Nachbar-Repos gar nicht — und das ist die Datei, die das Modell beim Audit tatsächlich bekommt. Wer ein Finding gegen `FID-003` schreibt, sollte ohne Umweg über das README wissen, welcher Skill die Behebung beschreibt.

Die Tabelle steht in «Übergabe & Folge-Skills», wo der Rückweg ohnehin hingehört, und trägt dieselbe dritte Spalte wie im README: nicht die Rolle des Repos, sondern **seine Regeln in diesem Katalog**. Für `mcp-transport-hardening` ist dort auch die Lücke benannt — seine Regeln 2 und 5–7 hat der Katalog nicht, und das ist von dieser Seite aus die nützlichere Information als eine ungefähre Zuordnung.

Derselbe Nachzug ist in den drei anderen Skill-Repos gelaufen: Die Kette stand überall im README und in keiner der Dateien, die der Skill selbst ausliefert. Der Guard aus dem Eintrag oben prüft weiterhin nur die READMEs — `SKILL.md` ist pro Repo verschieden aufgebaut und trägt bewusst eine repo-eigene dritte Spalte.

### Geändert — «Die Skill-Familie» heisst jetzt «Die MCP-Qualitätskette»

Die Tabelle nannte vier Skills plus `mcp-builder` und liess `mcp-continuous-auditor` weg. Der ist kein Skill, gehört aber in die Kette: Er ist das einzige Glied, das nach dem Audit weiterprüft, und `OPS-005` stammt aus ihm. Die Tabelle führt jetzt fünf Repos entlang des Lebenszyklus — vor dem Bau, im Bau, nach dem Bau, im Betrieb. `mcp-builder` steht daneben statt darin, weil es ein fremdes Repo ist und das gemeinsame Topic nicht tragen kann.

### Geändert — `OPS-005` bekommt eine fünfte Ausprägung: der Geltungsbereich des grünen Hakens

Die vier bisherigen Ausprägungen sind Abdeckungslücken — etwas lief nicht. Der Fall, der die fünfte auslöst, ist anders gelagert: Der Check lief, bestand, und war korrekt. Zu weit war nur, was aus ihm gelesen wurde. `ruff format --check .` belegt «formatgerecht unter der `line-length` dieses Repos»; gelesen wurde es als «formatgerecht». Für `scripts/check_version_sync.py`, das in 33 Repos liegt, war das zu wenig: eine 99 Zeichen lange Zeile, bei 100 einzeilig und grün, bei 88 mehrzeilig und rot. Der Bruch entstand beim Kopieren und fiel erst im Zielrepo auf, wo er wie ein Fehler am Skript aussah.

Die Mechanik dahinter stand seit `v1.5.0` in `SKILL.md` unter «Portfolio-Hygiene: ein Commit, 33 Repos» — und hat den Rückfall nicht verhindert. Das ist der eigentliche Befund: Die Sektion ist Anleitung für den, der ausrollt, und es gibt keinen Zeitpunkt, an dem etwas rot wird, wenn niemand sie liest. Der Check fragt deshalb nicht «kennt jemand die Regel», sondern «erzwingt die Pipeline sie». Dazu ein `Modus 3` in der Verifikation (Breiten auszählen, Kopien hashen, gegen jede Breite prüfen), ein Pass-Kriterium, zwei Anti-Patterns, ein Remediation-Schritt und die Gegenprobe — der neue Schritt muss anschlagen, **und** der gewöhnliche `ruff format --check .` muss dieselbe Zeile durchlassen; erst das belegt, dass er eine Lücke schliesst statt den lokalen Lint zu duplizieren.

Kein neuer Check: Ein eigener Eintrag bräuchte ein `applies_when` für «gehört zum Portfolio», das es im Profil nicht gibt — mit `always` liefe er bei jedem Einzelserver-Audit sinnlos durch. Als Ausprägung eines bestehenden Checks kostet er keine Applicability-Prüfung. Katalog-Zahlen unverändert, `evidence_required` und `severity` unverändert, `adoption` bleibt `advisory`. Kein Re-Audit-Auslöser nach §5: keine Severity angehoben, keine `applies_when` erweitert. Das ergänzte Pass-Kriterium ist neu, blockiert aber als `advisory` nicht.

### Geändert — `SKILL.md` Portfolio-Hygiene: 110 fehlte in der Breitenliste

Die Sektion nannte «88, 100 und 120», und die Prüfschleife lief über genau diese drei. Ein Durchlauf über alle 43 Portfolio-Repos zeigt vier Breiten: 24-mal 100, 5-mal 120, **2-mal 110** (`sbb-opendata-mcp`, `termdat-mcp`), 1-mal 88 (`swiss-snb-mcp`, ohne Eintrag und damit auf dem ruff-Default). Die Zahlen stehen jetzt mit Beleg in der Sektion, die Schleife prüft vier Werte.

Praktisch ändert das wenig — wessen zusammengezogene Form in 88 Spalten passt, hält bei jeder Breite darüber —, aber die Sektion behauptete eine vollständige Aufzählung und war es nicht. Die Formulierung sagt jetzt «jede Breite ab 88» statt «alle drei Breiten», damit die Regel nicht wieder an einer Liste hängt. Dazu ein Absatz am Ende, der auf `OPS-005` verweist: Die Sektion beschreibt die Regel, der Check erzwingt sie.

### Geändert — Ruff-Regelsatz auf den Portfolio-Standard angehoben

Der Regelsatz startete bewusst schmal (`E4`, `E7`, `E9`, `F`), damit die Einführung von Ruff nicht an über hundert Befunden hängenblieb. Er steht jetzt auf demselben Satz wie das übrige Portfolio: zusätzlich `I` (Import-Sortierung), `UP` (pyupgrade), `B` (bugbear), `C4` (comprehensions), `SIM` (simplify) und `RUF`. `RUF001`–`RUF003` bleiben aus — die deutsche Prosa nutzt bewusste Typografie (—, –, →), die diese Regeln als Verwechslungszeichen melden würden.

113 Befunde, davon 98 automatisch behoben. Die beiden grössten Gruppen sind rein mechanisch: 37 × `UP009` (`# -*- coding: utf-8 -*-`, in Python 3 ein No-op, da UTF-8 ohnehin die Standard-Quellcodierung ist) und 29 × `I001` (Import-Sortierung). **Diese Zeilen haben nichts mit dem Laufzeit-Encoding zu tun** — dafür sorgen weiterhin `PYTHONUTF8=1` und `force_utf8_stdio()`, beide unangetastet.

19 × `UP017` ersetzt `timezone.utc` durch `datetime.UTC`. Das ist ab Python 3.11 verfügbar; `target-version` steht auf `py311` und die Matrix fährt 3.11 und 3.13.

15 Befunde brauchten Handarbeit, drei davon mit inhaltlicher Wirkung:

* **`B904` (2 ×, `tools/tracker_sync.py`)** — die `TrackerError` der Notion-Anbindung verdeckte bisher ihre Ursache. Jetzt `raise … from e`, womit im Traceback sichtbar bleibt, ob ein `HTTPError` oder ein `URLError` dahintersteht. Für einen Katalog, der mit `OBS-007` Fehler-Diagnostizierbarkeit verlangt, war das die eigene Baustelle.
* **`RUF012` (3 ×)** — veränderliche Klassenattribute (`FIELD_MAP`, `FAIL_HIGH`, `PREVIOUSLY_BUGGY_CHECKS`) tragen jetzt `ClassVar`.
* **`RUF043`** — `pytest.raises(match="summary.json not found")`: der Punkt ist ein Regex-Metazeichen und hätte auf jedes Zeichen gepasst. Jetzt maskiert.

Der Rest ist Kosmetik: sechs ungenutzte Entpackungen mit `_`-Präfix gekennzeichnet, zwei Listen-Konkatenationen entpackt, ein `if`/`else` zum Ternär.

Testsuite unverändert 441 bestanden, Smoke-Test exit 0.

### Behoben — Setup-Anleitung war in PowerShell nicht lauffähig

`pip install pre-commit && pre-commit install` in beiden READMEs: `&&` ist in PowerShell 5.1 ein Syntaxfehler. Jetzt zwei Zeilen, gültig in Bash wie in PowerShell — passend dazu, dass das Repo Windows ausdrücklich unterstützt und die Test-Matrix dort läuft.

### Ergänzt — `ARCH-014`: Retry-Politik gegenüber der Quelle

Beim Formulieren von `OBS-007` fiel auf, dass der Katalog zwar regelt, was in der Meldung steht, wenn alle Versuche verbraucht sind, aber nirgends, **was, wie schnell und wie lange** überhaupt wiederholt wird. `Retry-After` kam in keinem der 94 Checks vor, `429` nur als Beispiel für einen Execution-Error in `OBS-001`.

Der neue Check verlangt: keine Wiederholung bei 4xx ausser 429; gestreuten Backoff; `Retry-After` gelesen und der eigenen Kurve vorgezogen; ein Gesamtbudget in Sekunden, das **unter** dem Timeout des aufrufenden MCP-Clients liegt; Wiederholung auf genau einer Ebene (Transport-Retries stapeln sich multiplikativ); und eine gekennzeichnete Degradation statt stiller alter Zahlen.

Der Portfolio-Durchlauf über zehn Server begründet die Adoptionsstufe: Acht haben einen Retry-Pfad, **keiner** liest `Retry-After`, **keiner** streut seinen Backoff. Drei Server sahen zunächst nach Jitter aus — zweimal war es das Wort «uniform» in einem Prosa-Kommentar, einmal ein eigener Rate-Limiter, der 429 *aussendet*, statt ihn zu lesen. `enforced` am Tag des Merges wäre ein rotes Portfolio, und das ist der Weg, auf dem Checks zurückgenommen statt übernommen werden.

`high`, `adoption: advisory`, `applies_when: tools_make_external_requests == true`. Einordnung unter `ARCH` neben `ARCH-010` (ist eine Wiederholung *sicher*) und `ARCH-013` (derselbe ausgehende Pfad); dieser Check fragt, ob sie *angemessen* ist.

Katalog: 94 → 95 Checks, `ARCH` 13 → 14.

### Geändert — `OBS-007` auf `enforced` promoviert

Derselbe Durchlauf hat die Annahme widerlegt, mit der `OBS-007` advisory startete. Acht der zehn Server haben einen Retry-Pfad; **zwei** davon verletzen den Check:

| Server | Befund |
|---|---|
| `lindas-mcp` | `f"Last error: {last_error}."` — bei `ConnectError` leer, und darunter folgt «this often means the query was too broad», eine Ursachenbehauptung, die dann nachweislich nicht zutrifft |
| `termdat-mcp` | `log.error("termdat.unreachable", attempts=…, error=str(last_error))` ohne `error_type`; die Retry-Zeile eine Ebene darüber verwendet `error=type(exc).__name__` korrekt |

Die übrigen sechs bestehen, und zwar aus einem Grund, der den Check schärft: `raise last_exc` reicht die ursprüngliche Exception samt Typ und Traceback weiter und erfüllt ihn automatisch. Verletzt wird er nur beim **Einpacken** in eine neue Meldung. Der Check ist damit eng geschnitten und hatte im Sample keine falschen Positive — ein Check, der weder breit streut noch daneben trifft, gewinnt durch Nichtblockieren nichts mehr.

Beide Fail-Muster sind jetzt in `OBS-007` aufgenommen. Der `log.error(..., error=str(exc))`-Fall fehlte, weil ein strukturiertes Event mit gefülltem `attempts`-Feld vollständig aussieht: ein leeres `error`-Feld fällt in JSON weniger auf als in einem Satz.

Advisory-Brücke danach: `ARCH-014` und `OPS-005`.

### Ergänzt — Ruff, ein `lint`-Workflow und ein Guard auf die eigenen Pins

Das Repo war ungelintet und unformatiert: 37 Python-Dateien, kein Ruff, kein Lint-Job. Neu gibt es `ruff.toml`, `.github/workflows/lint.yml` und Pre-Commit-Hooks, die diesen Job lokal vorziehen.

Der Regelsatz ist bewusst schmal — exakt der, den Ruff heute per Default aktiviert (`E4`, `E7`, `E9`, `F`). Er steht trotzdem explizit in der Konfiguration, weil ein `select` die eingebauten Defaults vollständig ersetzt und der erzwungene Satz damit stabil bleibt, auch wenn eine spätere Ruff-Version ihre Defaults ändert. Der strengere Satz aus dem übrigen Portfolio (`I`, `UP`, `B`, `C4`, `SIM`, `RUF`) hätte 101 Befunde gekostet statt 12; ihn nachzuziehen bleibt ein eigener Commit.

Die Formatierung liegt getrennt in einem reinen `style:`-Commit — 36 von 37 Dateien, ohne jede inhaltliche Änderung. Belegt ist das nicht durch Zusicherung, sondern durch einen AST-Vergleich vor und nach dem Lauf: 35 Dateien exakt identisch, bei `tools/agent_run_log.py` normalisiert Ruff die Einrückung eines Docstrings, und ein zweiter Vergleich mit whitespace-normalisierten String-Konstanten zeigt, dass das der einzige Unterschied ist.

`tools/check_ruff_pin.py` schliesst die Lücke, die der Hook selbst aufmacht. Ruff ist jetzt an zwei Orten gepinnt — `rev:` im Hook und `ruff==` im Workflow. Laufen sie auseinander, formatiert der Hook nach der einen und die CI prüft nach der anderen Version: der Hook meldet grün, die CI wird rot. Abgesichert wäre das sonst nur durch einen Kommentar, der darum bittet, beide zusammen zu bumpen — dieselbe Bauart von Lücke, gegen die `DRIFT-003` steht.

Der Guard folgt der Hausform von `check_repo_description.py`: `compare()` ist eine reine Funktion über zwei Strings, ohne Dateisystem testbar, und ein fehlender Pin ist ein Befund statt eines stillen Bestehens. Zehn Tests decken das ab, darunter der Fall, dass die `rev` eines *anderen* pre-commit-Repos nicht mit Ruffs verwechselt wird, und ein Test gegen die echten Repo-Dateien — sonst wäre der Guard grün, ohne auf das Format zu passen, das er prüfen soll.

Die Testsuite bleibt unverändert bei 431 bestandenen Tests, dazu die 10 neuen.
### Ergänzt — `OBS-007`: maskiert nach aussen, aussagekräftig nach innen

`OBS-002` verlangt, dass Fehler-Details das LLM nicht erreichen, und verweist sie ins Server-Log. Was dort ankommt, prüfte der Katalog nicht. Der neue Check schliesst die Gegenrichtung: Der Text, den der Server für sich behält, muss etwas sagen.

Der Fundort ist `swiss-efv-mcp` ([#16](https://github.com/malkreide/swiss-efv-mcp/pull/16)). Die nächtliche Live-Suite scheiterte an einer Netzstörung, viermal mit derselben Meldung:

```
RuntimeError: Upstream unreachable after retries:
```

Satzende. Ursache: `httpx.ConnectTimeout`, `ReadTimeout` und `ConnectError` tragen ein leeres `str()`, und `f"...: {last_error}"` expandiert entsprechend zu nichts. Weder Fehlermodus noch Ziel noch Anzahl Versuche — also keine der drei Angaben, wegen derer man die Meldung liest. Der Server erfüllte `OBS-002` mustergültig; die Maske sass, dahinter stand nichts.

Bemerkenswert ist weniger der Einzelfall als die Klasse: Ein Text, der nach aussen maskiert wird, hat im Normalbetrieb keinen Leser. Er wird genau einmal gebraucht, im Störungsfall, und bis dahin bemerkt niemand, dass er leer ist. Das ist die Nebenwirkung des eigenen Rats, und `f"...: {exc}"` ist dabei die naheliegende Schreibweise, kein Ausrutscher.

Der Check verlangt Exception-Typ, benanntes Ziel (ohne Query-String und Credentials, `SEC-013`), Anzahl Versuche, `raise ... from` — und einen Test auf den Fall `str(exc) == ""`, ohne den der Text beim nächsten Refactoring wieder verfällt.

`medium`, `adoption: advisory`, `applies_when: tools_make_external_requests == true`. Advisory, weil das beanstandete Muster mutmasslich breite Teile des Portfolios trifft: Der Check meldet, blockiert aber nicht, bis ein Portfolio-Durchlauf zeigt, ob er richtig geschnitten ist. Damit stehen zwei Checks auf der Brücke (`OBS-007`, `OPS-005`).

Katalog: 93 → 94 Checks, `OBS` 6 → 7.

### Ergänzt — `OPS-001`: was die Live-Suite kostet, wenn die Quelle schweigt

Derselbe Vorfall, zweiter Befund. `OPS-001` begründet die Trennung von Unit- und Live-Tests unter anderem damit, dass Live-Tests bei Outages scheitern. Was sie dabei **kosten**, stand nirgends — `timeout-minutes` kam in keinem der 93 Checks vor, und das Nightly-Beispiel des Checks hatte selbst keins.

Bei `swiss-efv-mcp` legte jeder Live-Test einen eigenen Client an. Damit war der Cache wirkungslos, und die Retry-Leiter (4 Versuche × 60 s plus Backoff, rund 254 s) lief pro Test erneut: vier Tests, 17 Minuten, für die Information «Host nicht erreichbar». Nach der Umstellung auf einen geteilten Client 10 Sekunden.

Neu in `OPS-001`: Modus 5 mit zwei greps, drei Pass-Kriterien (`timeout-minutes` im Live-Workflow, geteilter Client samt Teardown, Test-Timeouts enger als die Prod-Defaults), drei Zeilen in *Common Failures* und ein Remediation-Schritt. Der Nebeneffekt ist nicht nur Laufzeit: Ohne geteilten Client lädt jeder Test denselben Dump erneut — vermeidbare Last auf fremder, meist unfinanzierter Open-Data-Infrastruktur.

Keine Änderung an Severity oder Reichweite von `OPS-001`; die neuen Kriterien erweitern das Prüfkriterium und lösen damit Re-Audit-Fall (c) aus.

### Ergänzt — §5 kennt jetzt den Promotionsfall (`d`)

Punkt 5 der Katalog-Versionierung nannte drei Re-Audit-Auslöser: Severity angehoben (a), `applies_when` erweitert (b), Prüfkriterium korrigiert (c). Bei der Promotion von `DEP-001` auf `enforced` in v1.5.0 traf **keiner** davon zu — Severity blieb `high`, Reichweite blieb `always`, das Kriterium blieb Wort für Wort. Nach dem Buchstaben der Regel wäre die Re-Audit-Liste leer gewesen, während in Wahrheit jeder Server mit einer ungedeckelten Range in diesem Moment seine Production-Readiness verlor.

Der Grund ist strukturell: **Die Adoptionsstufe ist der einzige Hebel im Katalog, der ein Verdikt kippt, ohne dass sich ein Feld ändert, das die Regel las.** Genau dieselbe Lehre wie bei b) und c) in v1.3.0, eine Achse weiter — dort war der Auslöser, dass ein Release ohne jede Severity-Änderung trotzdem zwei Re-Audit-Gründe hatte.

Neu als **d)**, mit den drei Abgrenzungen, die sonst nachgefragt würden:

- Nur bei `critical`/`high`. Bei `medium`/`low` blockierte auch vorher nichts, die Promotion ändert an keinem Verdikt etwas — deshalb war `DRIFT-006` kein Auslöser und `DEP-001` einer.
- Die Gegenrichtung (Demotion auf `advisory`) löst kein Re-Audit aus, kann aber ein Verdikt nachträglich grün machen. Das gehört in den CHANGELOG, nicht in die Warteschlange — dieselbe Konstruktion wie bei b).
- Betroffen sind Audits, deren `production_ready: true` sich darauf stützte, dass dieses Finding nicht zählte.

Dazu zwei Stellen, die auf den Fall zeigen mussten: §2.3 Schritt 3 verweist jetzt auf §5d, und die zweite Eselsbrücke zu Punkt 5 nennt die vierte Achse («…oder ob der Befund noch folgenlos bleibt»).

**Miterledigt, weil derselbe Diff die Stelle berührt:** §2.3 Schritt 3 hält jetzt auch fest, was gilt, wenn Schritt 2 übersprungen wird — eine Promotion ohne dazwischenliegenden Portfolio-Durchlauf stützt sich auf «Rückstand bewusst akzeptiert» und nicht auf ausgewertete Advisory-Findings. Welches von beidem gilt, gehört in den CHANGELOG-Eintrag; eine Promotion, die Evidenz behauptet, die nicht erhoben wurde, ist der Fehler aus `OPS-004`. Genau dieser Fall lag bei `DEP-001` vor und steht dort auch so.

Reine Prozess-Regel, kein Check angefasst: 93 Checks in zwölf Kategorien, alle `applies_when`, `severity` und `adoption` unverändert, 431 Tests.

## [v1.5.0] — 2026-08-02 — Schweigen ist kein Freispruch

**Drei neue Checks** (`IDENT-007`, `DEP-001`, `DRIFT-006`) mit der neuen Kategorie `DEP` — der Katalog wächst von 90 auf **93** —, **zwei erweiterte** (`FID-003`, `IDENT-001`), ein abgegebener Prüfgegenstand (`IDENT-006`) und mit §2.6 eine Regel, die für den Katalog selbst gilt.

Der Titel ist die Eselsbrücke aus §2.6, und er beschreibt die Herkunft fast aller Einträge unten. Jeder von ihnen kommt aus einem Fall, in dem nichts gemeldet wurde und das als Freispruch gelesen wurde: `IDENT-001` erklärte 24 Pakete für unauffällig, von denen 16 drifteten; bei `IDENT-007` stimmten die Versionsnummern und die Installation war tot; `DEP-001` änderte das Artefakt ohne einen einzigen Commit; und `FID-003` liess einen abgewiesenen Request als Leermenge durchgehen — mit dem Hinweis, die Suche zu verbreitern. Vier verschiedene Ebenen, eine Fehlerform.

Kein Re-Audit-Auslöser nach §5 der Katalog-Versionierung; die Begründung steht unter «Katalog-Zahlen».

> **Zur Lesart der Zahlen in diesem Abschnitt:** Jeder Eintrag nennt den Katalogstand *zum Zeitpunkt seiner Änderung*. Die Einträge weiter unten sagen deshalb «90 Checks in 11 Kategorien», und das war dort richtig. Der Stand, den dieses Release ausliefert, steht hier oben: **93 Checks in zwölf Kategorien, 431 Tests.**

### Geändert — `DEP-001` und `DRIFT-006` sind `enforced`

Beide gingen den Weg aus §2.3: als `advisory` gemergt, jetzt promoviert. Die Advisory-Liste steht damit wieder bei einem Eintrag (`OPS-005`) — so sieht eine leere Brücke aus, nicht eine abgeschaltete.

**Was sich dadurch tatsächlich ändert, ist nur bei einem der beiden etwas.** `DRIFT-006` trägt `medium`; blockierend sind nur `critical` und `high`, das Finding wurde also schon vorher gezählt und geführt und ändert an keinem Verdikt etwas. `DEP-001` trägt `high` und `applies_when: always`: **Ab jetzt verliert jeder Server mit einer ungedeckelten Range auf einer Abhängigkeit, aus der er importiert, seine Production-Readiness.** Nach dem Befund, der den Check ausgelöst hat, ist das kein Randfall, sondern der Normalzustand im Portfolio.

**Offen gesagt, welcher Schritt übersprungen wurde.** §2.3 sieht zwischen Merge und Promotion einen Portfolio-Durchlauf vor, dessen Advisory-Findings zeigen, ob der Check richtig geschnitten ist. Dieser Durchlauf hat nicht stattgefunden — zwischen dem Merge beider Checks und dieser Promotion liegt keiner. Die Promotion stützt sich deshalb nicht auf ausgewertete Advisory-Findings, sondern auf den zweiten in §2.3 genannten Grund: **der Rückstand ist bewusst akzeptiert.** Das ist zulässig und die Entscheidung der Maintainerin; unausgesprochen zu lassen, worauf sie sich stützt, wäre der Fehler, den `OPS-004` beschreibt.

**Re-Audit-Folge.** §5 nennt drei Auslöser — Severity angehoben, `applies_when` erweitert, Prüfkriterium korrigiert. Eine Promotion ist keiner davon *wörtlich*, für die betroffenen Server aber von 5a nicht zu unterscheiden: Ein blockierender Check greift, wo vorher keiner griff. Für `DEP-001` (`high`) gilt deshalb ausdrücklich, was 5a anordnet — bestehende Audit-Ergebnisse sind insoweit nicht mehr gültig. Für `DRIFT-006` (`medium`) nicht, weil dort nie etwas blockierte. Dass §5 den Fall nicht selbst benennt, ist eine Lücke in der Regel und kein Grund, die Folge hier auszulassen.

Nachgezogen: der Pin in `tests/test_adoption_stage.py` und der Advisory-Satz in beiden READMEs. Keine Katalog-Änderung im Übrigen: 93 Checks in zwölf Kategorien, alle `applies_when` und `severity` unverändert, 431 Tests.

### Ergänzt — `FID-003` gilt in beide Richtungen: ein Fehlschlag ist keine Leermenge

`FID-003` führte «Leermenge als `isError` maskiert» seit dem ersten Tag als Anti-Pattern. Die Gegenrichtung stand nirgends, und sie ist die häufigere: **Ein Transport- oder Autorisierungsfehler kommt bei der aufrufenden Schicht als Fehlschlag ohne Daten an — also wie eine Leermenge**, und wer nur prüft, ob Datensätze da sind, reicht ihn als solche durch.

Gemessener Fall aus dem Transport-Vorfall: Eine Anfrage mit fremdem Host-Header bekommt `HTTP 421` mit dem Body `Invalid Host header` (Ursache in `SEC-016` und `SEC-024`). Daraus wird ein Result mit `returned: 0` — und, wenn der Server diesen Check sonst sauber erfüllt, mit dem Hinweis aus genau dieser Prüfung: Wildcard versuchen, Felder erweitern. Der Hinweis zeigt dann auf die Query, während die Abfrage nie angekommen ist. **Ein Konfigurationsfehler unterläuft damit den Check, der das Raten verhindern soll** — die Umsetzung macht den Fall schlimmer als die Nicht-Umsetzung.

Kein neuer Check, nach §2.5 Frage 2: Es fehlte keine Dimension, die Verification griff nur auf einen Pfad. Die Gegenprobe zum Sammelbehälter fällt hier eindeutig aus — das Kriterium ist dasselbe (was das Modell sieht, wenn keine Datensätze kommen) und in einem Schritt behebbar (Fehlerkanal statt Result).

Dazu ein dritter Verifikationsmodus, weil dieser Pfad ohne Bestand prüfbar ist: den Abruf gezielt scheitern lassen und schauen, was am Tool ankommt. `isError` mit Konfigurations-Meldung ist `pass`, jedes wohlgeformte `returned: 0` ist `fail` — und lief das Harness nicht, ist es `todo`, nicht `pass` (§2.6). Katalogstand unverändert: 93 Checks in zwölf Kategorien.

### Hinzugefügt — `IDENT-007`: das veröffentlichte Artefakt startet in einer leeren Umgebung

Die Gesundheits-Achse, die `IDENT-006` im Eintrag weiter unten dazubekommen hat, ist jetzt ein eigener Check. Der Auslöser ist ein zweiter Fall derselben Klasse, diesmal bei `swiss-energy-mcp`: **Die Versionsnummern stimmten überein, der Gap-Check war zufrieden — und die Installation war trotzdem tot.** Nicht weil die Prüfung falsch gerechnet hätte, sondern weil sie eine andere Frage beantwortet.

Zwei Checks statt einem, weil §2.5 des Skills genau dieses Signal nennt: Sobald eine Erweiterung ein «oder» in die Pass-Criteria zwingt, das mit dem ursprünglichen Kriterium nichts zu tun hat, ist es ein neuer Check. `IDENT-006` hatte seit dem Umbau zwei Achsen, zwei Kriterienblöcke, zwei Befundcode-Tabellen und zwei Remediation-Stränge — und ein Verstoss auf der einen Achse war in einem Schritt behebbar, auf der anderen nicht. Ab jetzt:

| Check | Frage | Ist die Antwort messbar aus Metadaten? |
|---|---|---|
| `IDENT-006` | Hat jemand vergessen zu publizieren? | ja — Versionsnummern in Repo, Tag und Index |
| `IDENT-007` | Läuft das, was auf dem Index liegt? | nein — nur durch Installieren und Starten |

Neu gegenüber der Fassung in `IDENT-006` ist vor allem **die Umgebung als Teil des Kriteriums**. «Frisch» genügt nicht; die Umgebung muss *leer* sein. Ein venv mit dem Lockfile des Repos pinnt genau die Verschiebung weg, die den Vorfall ausmacht, und ein `pip install -e .` prüft den Branch — also das, was CI ohnehin prüft. Dazu ein dritter Modus, der fragt, ob die Prüfung **wiederkehrend** läuft: Der Zustand kann sich ohne Commit ändern, deshalb ist eine einmalige Messung hier ein Datum und kein Ergebnis.

`IDENT-007` ist **`enforced`**, nicht `advisory`. Der Weg über die Advisory-Stufe (§2.3) existiert, damit eine *neue Forderung* das Portfolio nicht am Merge-Tag rot färbt. Diese Forderung ist nicht neu — sie stand seit dem letzten Eintrag als Achse 1 in `IDENT-006` und war dort blockierend. Sie als `advisory` einzutragen wäre eine stille Demotion, also genau das, wovor die Adoptionsstufe schützen soll.

### Hinzugefügt — Kategorie `DEP` mit `DEP-001`: Obergrenzen für Abhängigkeiten, die den Import tragen

`mcp[cli]>=1.28.1` sieht aus wie eine Mindestanforderung und ist eine Vollmacht. Am 2026-07-28 erschien `mcp` 2.0.0 und entfernte `mcp.server.fastmcp` ersatzlos; von da an löste jede frische Installation zweier Portfolio-Server eine Major-Version auf, gegen die ihr Code nicht lief. **Kein Commit, kein roter Test, kein Release — und trotzdem ein anderes Artefakt.**

Bisher stand das als Anti-Pattern-Zeile und als Remediation-Schritt in `IDENT-006`. Das war zu wenig: Es ist keine Nachbemerkung zu einem Release-Problem, sondern die Ursache einer eigenen Fehlerklasse, und sie ist an einer anderen Stelle zu beheben (`pyproject.toml`, nicht der Release-Prozess). Nach §2.5 ist das die dritte Frage mit «ja» — eine eigene Prüfdimension, kein zu enger Zuschnitt eines bestehenden Checks. Die Kategorie `DEP` heisst deshalb nicht «Dependencies», sondern steht für den **Auflösungsraum des publizierten Artefakts**: den Bereich, den das Paket der Zukunft offenlässt.

Der Check verlangt ausdrücklich **nicht**, alles zu deckeln — das hält Sicherheitspatches zurück und macht den Server mit anderen Paketen unvereinbar. Gedeckelt gehört, was beim Major-Wechsel den Import bricht: Abhängigkeiten, aus deren Modulpfaden importiert wird, deren Typen abgeleitet werden, und das SDK ausnahmslos. Und weil ein `<3` nach zwei Jahren kein Schutz mehr ist, sondern der Grund für eine tote Major-Version, sind Deckel und automatisierter Anhebungs-PR ein Paar — das steht als Kriterium drin, nicht als Empfehlung.

Drei Mechanismen, die den Vorfall nicht verhindert hätten und regelmässig dafür gehalten werden, stehen als Tabelle im Check: das Lockfile (gilt für die Entwicklungsumgebung), grüne CI (löst nicht auf, was heute aufgelöst würde) und ein frisch geschnittenes Release (die Range wirkt beim Installieren, nicht beim Publizieren).

`DEP-001` ist **`advisory`**: eine neue Forderung, die am Merge-Tag einen grossen Teil des Portfolios träfe. Das ist der Fall, für den §2.3 die Stufe vorsieht.

### Hinzugefügt — `DRIFT-006`: der CHANGELOG darf dem Code nicht widersprechen

Bei `swiss-energy-mcp` stand im `[Unreleased]`, die Migration auf 2.x bleibe «a separate, deliberate piece of work». Sie war längst gemergt. Der Satz hatte den PR überlebt, der ihn widerlegte.

**Prosa, die dem Repo widerspricht, ist schlimmer als fehlende Prosa.** Eine Lücke führt dazu, dass jemand nachsieht; ein falscher Satz führt dazu, dass niemand nachsieht — er beantwortet die Frage plausibel, bevor sie gestellt wird. Im Fall oben lieferte er zusätzlich eine fertige Erklärung für einen dringenden Zustand: Ein Artefakt, das auf dem Index nicht mehr startete, sah aus wie die bekannte, bewusst zurückgestellte Migration statt wie ein Ausfall. Die falsche Prosa war die Deckung, unter der ein Befund liegen blieb.

Derselbe Mechanismus wie in `DRIFT-003`, eine Ebene höher: Dort erfüllt der Degradationspfad die Assertion, hier erfüllt die veraltete Absicht die Frage. Beide Male sieht der Ausfall aus wie der erwartete Fall — deshalb steht der Check in `DRIFT` und nicht in `IDENT`.

Abgegrenzt gegen die beiden Nachbarn: `IDENT-004` prüft eine **Zahl** in der Doku (mechanisch vergleichbar, per Skript erzwingbar), `IDENT-006` prüft, ob `[Unreleased]` zu **alt** ist. `DRIFT-006` prüft, ob der Inhalt **wahr** ist. Für diesen dritten gibt es kein Skript — Zahlen lassen sich vergleichen, Sätze nicht —, und genau deshalb überlebt die Sorte Fehler am längsten. Der Check sagt das über sich selbst: Sein `grep`-Modus sammelt Kandidaten und **eine leere Trefferliste ist kein Pass**, weil ein Absichtssatz ohne jedes Schlüsselwort auskommt.

Ebenfalls `advisory`, aus demselben Grund wie `DEP-001`.

### Geändert — `IDENT-006` gibt die Gesundheits-Achse ab und misst nur noch den Abstand

Die Lücken-Kriterien bleiben Wort für Wort. Entfernt sind Achse 1 (installiert/importiert/startet/antwortet), ihre Befundcodes und die zugehörige Remediation — sie stehen jetzt in `IDENT-007`. Was bleibt, sagt der Check jetzt explizit über sich: Er vergleicht **Etiketten**, und drei gleiche Etiketten heissen genau eines — niemand hat vergessen zu publizieren.

Der Abschnitt «Was dieser Check nicht sagt» führt den Fall vor, der die Trennung erzwungen hat: `zurich-opendata-mcp` `0.5.1` bestand **jedes Kriterium dieses Checks** und war tot. Ein grünes `IDENT-006` war dort die Wahrheit und trotzdem wertlos. Als Kriterium ergänzt: `IDENT-007` wurde separat beantwortet und ein Pass hier nicht als Beleg dafür verbucht.

Modus 1 ist damit wieder `--metadata-only` — die billige Hälfte, zwei Requests und etwas Git. Der Aufruf ohne das Flag ist ab jetzt `IDENT-007`.

### Geändert — `IDENT-001` vergleicht den Produkt-Token normalisiert

Zwei von 33 Paketen im Sweep senden einen Produkt-Token, der nicht der Dist-Name ist:

| Dist-Name | gesendeter Token |
|---|---|
| `swisstopo-mcp` | `SwisstopoMCP/…` |
| `zurich-opendata-mcp` | `ZurichOpenDataMCP/…` |

Beide sind korrekt — der Token identifiziert den Server eindeutig. Falsch war der **Vergleich**: Das vorgeschriebene Muster `<dist>/<Ziffer>.<Ziffer>` trifft `SwisstopoMCP/0.3.1` nicht. Bei genau diesen beiden Servern fiel der Check also entweder in «kein User-Agent gefunden» oder — schlimmer — in die Befundklasse für *fremde* User-Agents, die für gefälschte Browser-Kennungen reserviert ist.

Das ist die unangenehme Stelle: Ausgerechnet ein Server, der seinen User-Agent als Literal führt, wurde von der Literal-Suche nicht gesehen. Der Check war dort blind für genau das, wogegen er existiert. Zwei von 33 ist keine Randerscheinung, sondern eine Schreibweise, die jeder zweite Autor plausibel findet.

**Neu: vor dem Vergleich normalisieren** — `casefold`, Trennzeichen entfernt, auf beiden Seiten, und nur für die Identität des Tokens; die Versionsnummer daneben wird weiter exakt verglichen. Der `grep` in Modus 1 macht dasselbe (`-i`, jeder Trenner optional), mit dem bisherigen wörtlichen Aufruf als Gegenbeispiel daneben. Dazu zwei Grenzen, die mit drinstehen: Weiter zu normalisieren, bis irgendetwas passt, macht die Prüfung wertlos (`Mozilla` muss fremd bleiben) — und ein Token, der auch normalisiert nicht passt, ist `unverified` und von Hand zuzuordnen, weder Pass noch automatisch «fremd».

### Hinzugefügt — `SKILL.md` §2.6: «Ein Check, der nichts findet, muss sagen können, ob er gesucht hat»

Die Regel hinter `unverified` in der Identitäts-Probe, jetzt als Regel für den **Katalog selbst**. Ein Check hat drei Ausgänge, nicht zwei, und der dritte — «nicht gesucht, oder gesucht und die Form nicht erkannt» — verschwindet in der Praxis ohne Zutun: «nichts gefunden» und «nicht hingeschaut» erzeugen dieselbe Beobachtung, nämlich eine leere Ergebnisliste. Zusammenfallen tun sie immer nach `pass`, weil ein Werkzeug meldet, was es findet, und nicht, was es nicht gesucht hat.

Der Beleg steht in `IDENT-001`: Die erste Fassung der Probe erklärte **24 Pakete für unauffällig, von denen 16 drifteten**. Kein Fehler in der Vergleichslogik — sie erkannte die Form des User-Agents nicht und meldete nichts. Nichts las sich als «in Ordnung». Zwei Drittel der Befunde gingen an dieser Stelle verloren, und die Zusammenfassung war grün.

Vier Konsequenzen für jeden Check im Katalog stehen im Abschnitt: ein Ausgang für «Harness lief nicht» in jedem `automated`-Modus (auf `todo`, nie auf `pass`); eine Pass-Criterion der Form «kein X gefunden» muss sagen, wie gesucht wurde; wo die Erkennung selbst scheitern kann, gehört das als eigener Befundwert in den Check; und die Gegenprobe gegen ein Repo, in dem der Verstoss sicher vorliegt. Verhältnis zu `OPS-005`: dieselbe Asymmetrie, andere Adressaten — `OPS-005` prüfen wir an fremden Repos, §2.6 schulden wir dem eigenen Katalog.

Dazu ein Anti-Pattern («Das Werkzeug hat nichts gemeldet, also ist der Check bestanden»), ein Punkt in der Qualitätschecklist und die Eselsbrücke *«Schweigen ist kein Freispruch.»*

### Hinzugefügt — `SKILL.md`: Portfolio-Hygiene für gemeinsam ausgerollten Code

Findings aus diesem Katalog treffen selten einen Server allein; die Remediation ist dann einmal geschrieben und 33-mal angewandt. Im Portfolio stehen `line-length` 88, 100 und 120 nebeneinander, und `ruff format` zieht einen Ausdruck zusammen, sobald er passt — beides für sich harmlos, zusammen der Grund für **einen roten CI-Lauf und 33 Force-Pushes**: Der Patch war in einem 120er-Repo geschrieben und getestet, sah überall gleich aus und war in jedem 88er-Repo nicht formatkonform.

Die Regel steht als eigener Abschnitt, und sie ist etwas schärfer formuliert als «für 88 schreiben»: Weil der Formatter in beide Richtungen arbeitet — umbrechen bei zu schmal, zusammenziehen bei zu breit —, hält ein identischer Text nur dann überall, wenn seine **zusammengezogene Form in 88 Spalten passt**. Dann hat kein Formatter etwas zu tun und alle drei Breiten erzeugen dasselbe. Praktisch: eine Zwischenvariable, ein kürzerer Bezeichner, eine Anweisung mehr. Dazu die Prüfschleife über alle drei Breiten vor dem Ausrollen, der zulässige Ausweg (pro Repo formatieren lassen — kostet aber die Vergleichbarkeit der 33 Diffs) und die Eselsbrücke *«Der schmalste Wert im Portfolio schreibt den Code.»*

### Katalog-Zahlen

**90 → 93 Checks, 11 → 12 Kategorien.** `IDENT` 6 → 7, `DRIFT` 5 → 6, neue Kategorie `DEP` mit 1. Severity-Verteilung 16 critical · 45 high · 31 medium · 1 low. Advisory sind jetzt drei statt einem: `OPS-005`, `DEP-001`, `DRIFT-006` — der Pin in `tests/test_adoption_stage.py` ist entsprechend erweitert, mit der Begründung, warum `IDENT-007` nicht dazugehört.

Kein Re-Audit-Auslöser nach §5 der Katalog-Versionierung: keine Severity angehoben, keine `applies_when` erweitert, kein Prüfkriterium korrigiert. `IDENT-007` trägt eine Forderung weiter, die als Achse 1 von `IDENT-006` bereits blockierend war; `DEP-001` und `DRIFT-006` blockieren als `advisory` nicht. Mitgezogen: die Kategorienliste im Slash-Command (sie ist Instruktion, nicht Doku), beide READMEs samt Provenance-Zeilen, `docs/roadmap.md` und die vier Guard-Tests. Das Muster für die Provenance-Zeilen in `test_readme_counts.py` kennt jetzt auch die Einzahl — «1 Check (`DEP-*`)» wäre sonst ungeprüft durchgelaufen, was §2.6 in eigener Sache wäre.

431 Tests, unverändert grün.

### Geändert — der Blindfleck aus `IDENT-006` in den übrigen `IDENT`-Checks

Nach dem Umbau von `IDENT-006` wurden `IDENT-001` bis `IDENT-005` auf dieselbe Frage geprüft: Messen sie die Quelle und schliessen daraus auf das Artefakt? Drei Befunde, in absteigender Schwere. Ausserdem referenzierte **kein einziger** `IDENT`-Check die beiden Identitäts-Proben des `mcp-continuous-auditor` — dieselbe Lücke, die bei `IDENT-006` für `shipped_probe.py` bestand.

**`IDENT-003` — der schärfste Fall, weil der Check ihn selbst beschreibt.** Sein Titel lautet «Werte, die die **Pipeline überschreibt**», seine These:

> Ein Wert, den die Pipeline zur Laufzeit überschreibt, wird nie geprüft.

Beide Modi lasen das Repo, und ein Kriterium verlangte wörtlich einen Check «auf die **committete** Fassung». Der committete Wert war geprüft, der geschriebene nicht — die These, auf den Check selbst angewandt. Neuer **Modus 3** liest zurück: Registry gegen Index (die Index-Seite liefert `shipped_probe.py`), oder die Transformation lokal gegen einen Tag ausführen statt den Workflow zu lesen.

Dabei ist ein realer Fund aufgefallen. Die Publish-Workflows des Portfolios schreiben:

```
jq --arg v "$VERSION" '.version = $v | .packages[0].version = $v' server.json
```

**Nur `packages[0]`.** Kriterium 2 dieses Checks verlangt für die committete Fassung ausdrücklich «*jeder* `packages[*]`» — die Pipeline, die diese Fassung ersetzt, erfüllt genau das nicht. Bei einem Server mit zwei Einträgen wäre der zweite im publizierten Manifest desynchron, und kein Kriterium hätte es gesehen. Aktuell führt jeder geprüfte Server genau einen Eintrag; das ist ein Zustand, keine Eigenschaft, und steht jetzt als Kriterium und als Anti-Pattern drin. Dazu die Nicht-Tag-Falle, die dieselben Workflows bereits kommentieren: Bei `workflow_dispatch` aus einem Branch ist `GITHUB_REF_NAME` der Branch-Name, und ein blindes `${VAR#v}` publiziert die Version `main`.

**`IDENT-001` — Achse vorhanden, Methoden belegt blind.** Der Check mass bereits am installierten Paket, schrieb dafür aber zwei Techniken vor, die an realen Servern versagt haben. Neuer **Modus 3** ist `published_probe.py`, das drei Strategien gleichzeitig fährt und zu jedem Befund festhält, welche ihn erzeugte:

| Strategie | Woran sie scheiterte |
|---|---|
| Regex auf `f"…{__version__}…"` | `lobbywatch-mcp` — die Variable heisst dort `PACKAGE_VERSION` |
| Modul-Namespace lesen (bisheriger Modus 2) | `seco-labor-mcp` — Wert in `_HTTP_KWARGS["headers"]["User-Agent"]`; `swiss-transport-mcp` — Literal inline im `httpx`-Konstruktor *innerhalb einer Funktion* |
| Quelltext-Literale (bisheriger Modus 1) | jeden f-String-User-Agent — nach dem Schrägstrich steht keine Ziffer zum Verankern |

Zwei Dinge, die dem Check ganz fehlten. Erstens die Zahl: Der Sweep im `pdf_ref` (2026-07-29, 30 Server) ist der **repo-seitige**. Ein zweiter am Folgetag installierte **33 publizierte Pakete aus dem Index — 16 sendeten eine andere Version, als die sie installiert wurden.** Alle 16 hatten den Fix gemergt, keines released. Zweitens `unverified`: Eine Probe, die keinen User-Agent findet, darf nicht melden, dass es keinen gibt. Genau so wurden 24 Pakete für unauffällig erklärt, 16 davon drifteten. Und ein **fremder** User-Agent — im Sweep eine gefälschte Browser-Kennung — ist eine eigene Befundklasse mit anderer Behebung, nicht Versionsdrift.

Ergänzt ist auch, dass die Exit-Vokabulare der beiden Proben **nicht** übereinstimmen: Bei `published_probe.py` heisst `2` «nicht installierbar», bei `shipped_probe.py` «Befund».

**`IDENT-002` und `IDENT-005` — Reichweite bestätigt, Abgrenzung ergänzt.** Beide prüfen zu Recht die Quelle. `IDENT-002` vergleicht installierte Metadaten gegen `pyproject.toml` — beide aus demselben Baum, sie können gar nicht widersprechen; wer daraus auf das publizierte Paket schliesst, macht den Fehler aus `IDENT-006`. `IDENT-005` prüft die *Form* des Fallback-Markers; dass der Marker im installierten Paket feuert (beschädigte Wheel-Metadaten), ist ein Befund gegen `IDENT-002`, sichtbar in `IDENT-001` Modus 3. Beides steht jetzt als Absatz und als Verweis drin, `IDENT-002` zusätzlich als Kriterium.

Keine Katalog-Änderung: 90 Checks in 11 Kategorien, alle `applies_when` und `severity` unverändert, 431 Tests unverändert.

### Geändert — `IDENT-006` bekommt eine zweite Achse: läuft das Artefakt überhaupt?

Der Check war lückenbasiert und hätte einen realen Vorfall durchgewunken. `zurich-opendata-mcp` `0.5.1`, reproduziert am 2026-07-31: Repo-Version, letzter Git-Tag und PyPI standen **alle drei auf `0.5.1`** — jeder Versionsvergleich meldete «in sync» — und das Artefakt starb beim Import.

```
ModuleNotFoundError: No module named 'mcp.server.fastmcp'
```

Gebrochen hatte nichts im Repository. `0.5.1` trug `mcp[cli]>=1.28.1` **ohne Obergrenze**; `mcp` 2.0.0 erschien am 2026-07-28 und entfernte das Modul ersatzlos. Das publizierte Artefakt änderte sich, ohne dass jemand es publizierte.

**Die Lehre, die dem Check fehlte, steht jetzt als eigener Abschnitt darin:** Versionsgleichheit über Repo, Tag und Index ist ein Vergleich von *Etiketten*. Sie sagt, dass niemand vergessen hat zu publizieren — nicht ob das Artefakt installiert, importiert oder antwortet. Die einzige Aussage darüber kommt daher, dass man es installiert und startet.

**Zwei Achsen statt einer.** Die bisherigen Lücken-Kriterien bleiben unverändert und richtig; sie waren im Vorfall sogar *erfüllt* — zwischen dem `mcp`-2.0.0-Release und dem Fund lagen ein bis drei Tage. Daneben steht jetzt die Gesundheits-Achse: installiert, importiert, startet, beantwortet einen echten `tools/call`, nicht zurückgezogen. **Ein Verstoss dort ist ein sofortiger Befund, unabhängig vom Alter der Lücke** — auch bei null unveröffentlichten Commits. Ist die Achse nicht gemessen worden, ist der Check `todo`, nicht bestanden.

### Geändert — `shipped_probe.py` ist der primäre Modus, `pip show` fliegt raus

**Modus 1** ist jetzt `scripts/shipped_probe.py` aus dem `mcp-continuous-auditor`: Installation der Distribution **aus dem Index in ein frisches venv**, Start des installierten Entry Points, echtes `initialize` plus echter `tools/call`. Die zwanzig Befundcodes der Probe sind auf die zwei Achsen aufgeteilt, mit den beiden, die erfahrungsgemäss falsch gelesen werden: `NOT_ON_INDEX` («nie publiziert», Prozess einrichten) gegen `STALE_ON_INDEX` («publiziert, aber hinterher», Workflow-Run ansehen) — und `TOOL_ERROR`, das für sich genommen auch eine Egress-Allow-List sein kann und nicht ungeprüft als Artefakt-Defekt gehört. Exit `127` ist kein Pass (`OPS-005`).

Der bisherige Metadaten-Vergleich wird **Modus 2** und behält seinen Wert — er ist billig und findet die Lücke. Sein Fail-Pattern-Block trägt jetzt aber auch den Fall, den er *nicht* sehen kann: drei gleiche Nummern, null Commits, totes Artefakt.

**Nebenbefund beim Verifizieren:** Der Check zeigte auf `release_gap.py`. Das ist seit dem Zusammenlegen **nur noch ein Kompatibilitäts-Shim** über `shipped_probe.py --metadata-only` — Argument-Weiterleitung und Exit-Code-Übersetzung, keine eigene Logik, im Quell-Repo ausdrücklich zur Löschung vorgesehen. Der Shim übersetzt ausserdem auf das alte Vokabular zurück und ebnet damit den Unterschied zwischen «Befund» und «Vergleich nicht möglich» wieder ein. Beide Verweise zeigen jetzt auf `shipped_probe.py`.

**In der Remediation ersetzt ein echter Start den `pip show`-Zweizeiler.** `pip show` beweist, dass ein Verzeichnis mit Metadaten angelegt wurde — nicht, dass ein `import` durchläuft. Genau diese Unterscheidung *war* der Vorfall: `0.5.1` installierte sauber. An seiner Stelle stehen Import-Test und ein `initialize`/`tools/list`-Handshake gegen den installierten Entry Point, mit den zwei Fallen, die ihn wertlos machen — stdin zu früh schliessen, und die eigene Umgebung mitbenutzen.

Zwei neue Schritte: die Ursache schliessen (Obergrenze in der Range; ein Lockfile schützt hier nicht, es gilt nicht für die Auflösung beim Nutzer) und die Gesundheit **wiederkehrend** prüfen — der Vorfall entstand nach einem korrekten Release, eine Prüfung nur beim Publish kann diese Klasse prinzipiell nicht sehen.

Acht neue Zeilen in «Common Failures». Keine Katalog-Änderung: 90 Checks in 11 Kategorien, `applies_when` und `severity` unverändert, 431 Tests unverändert.

### Geändert — `SEC-016` misst die Eigenschaft statt des Mechanismus

Zwei Pass-Kriterien waren so formuliert, dass sie an einer korrekten Implementierung vorbeigehen.

**Kriterium 2 verlangte «via Environment-Variable».** `zurich-opendata-mcp` löst dieselbe Aufgabe seit `0.7.0` mit `--host` und Default `127.0.0.1` — Absicht vollständig erfüllt, Kriterium wörtlich verfehlt. Der Check hätte ein Finding gegen eine korrekte Implementierung erzeugt und zur Gegenrichtung eingeladen: eine `MCP_HOST`-Variable nachzurüsten, die niemand liest, damit die Zeile grün wird. Der Mechanismus ist jetzt offen — Env-Var **oder** CLI-Flag.

**Wichtiger ist, was an die Stelle tritt.** Nicht «es gibt eine Option», sondern **der gesetzte Wert erreicht den Listener**. Das ist der Fehler, der hier real gebrochen war: Vor `0.7.0` hatte derselbe Server gar keine Konfigurationsfläche — `mcp.run(transport="streamable-http", port=…)` ohne `host=`, uvicorn band immer Loopback, kein Flag änderte daran etwas. Ein Kriterium der Form «es existiert eine Env-Var» hätte den Zustand angezeigt, aber den Folgefehler nicht gefangen, dass eine vorhandene Option den Listener nie erreicht. Aus einem Kriterium werden damit vier: konfigurierbar, Default Loopback, Wert kommt an, `0.0.0.0` steht in der Deployment-Konfiguration statt im Code.

**Neuer Modus 3 (`runtime_test`) misst genau das.** Das Startlog nennt die tatsächlich gebundene Adresse (`Uvicorn running on http://…`) — zwei Läufe, einer ohne Konfiguration, einer mit gesetztem Wert. Der Default-Lauf allein beweist nichts: Ein Server, der die Option ignoriert, besteht ihn und wirkt dabei besonders sicher. Nicht als Beleg zählt eine Logzeile, die der Server aus seiner **eigenen** Konfigurationsvariablen schreibt — die sagt, was er binden wollte, und wäre in genau dem Fehlerfall grün. Der bisherige `nmap`-Modus rückt auf 4.

### Geändert — die Startwarnung in `SEC-016` ist nicht mehr «Optional»

Sie war als optional geführt und ist es nicht. Nachgeprüft an allen drei Servern, aus denen die Belege stammen — `bag-health-mcp@f108657`, `swiss-transport-mcp@da6c629`, `zurich-opendata-mcp@2ea82d9`: Alle drei warnen beim Nicht-Loopback-Bind, `bag-health-mcp` nennt `SEC-016` dabei namentlich im Code.

**Der Auslöser stimmte allerdings nicht.** Das Kriterium hing die Warnung an eine **Container-Detection** — und die ist in keinem der drei implementiert. Ausgelöst wird überall durch die **fehlende Allow-List**. Wäre der alte Wortlaut einfach verbindlich gemacht worden, wäre ein Kriterium entstanden, das das gesamte Portfolio reisst, ohne dass ein einziger Server unsicherer geworden wäre. Das Kriterium nennt jetzt den Zustand, den die drei tatsächlich prüfen: Ein Bind ausserhalb Loopback ist nicht still, wenn keine Allow-List ihn kompensiert. Die Container-Heuristik steht in der Remediation als möglicher Zusatz — sie rät, wo die Allow-List-Prüfung weiss.

**Damit bedient dieselbe Logzeile zwei Checks**, und die Frage nach einer Doppelung wie bei `SEC-004`/`SEC-005` gehört beantwortet: `SEC-024` fragt, ob die *Abwesenheit der Allow-List* angesagt wird — Subjekt ist die Allow-List. Hier ist das Subjekt die **Exposition**. Ein Server kann hier bestehen und dort durchfallen und umgekehrt; wer die Zeile entfernt, verletzt beide. Eine Ursache mit zwei Wirkungen, kein Doppelbefund. Der Absatz steht in `SEC-016`, damit die Frage nicht bei jedem Audit neu gestellt wird.

Sechs neue Zeilen in «Common Failures», darunter der Auditor-Fehler selbst: ein CLI-Flag als Verstoss zu werten, weil keine Env-Var da ist.

Keine Katalog-Änderung: 90 Checks in 11 Kategorien, `applies_when` und `severity` unverändert, 431 Tests unverändert. Die Lockerung von Kriterium 2 kann nur Findings auflösen; die Verschärfung («Wert erreicht den Listener», Warnung verbindlich) bestehen alle drei geprüften Server bereits, deshalb ohne `adoption: advisory` nach `SKILL.md` 2.3.

### Ergänzt — die vierte Übernahme der eingehenden Allow-List, und was sie nicht ist

Der Abschnitt «Zitate, die nach diesem Release falsch sind» unter `v1.3.0` nennt drei gemergte Portfolio-PRs, die `SEC-005` für die eingehende Host-Allow-List zitieren. Die Vermutung, `zurich-opendata-mcp` habe dieselbe Fehlzuweisung in `0.7.0` übernommen, **ist nachgeprüft und trifft nicht zu.**

Nachgeprüft an `malkreide/zurich-opendata-mcp@2ea82d9`:

- Die Kontrolle **ist** dort implementiert — `MCP_ALLOWED_HOSTS`, portgenau verglichen, Loopback bleibt drin, `421` für alles andere, drei explizit entschiedene Fälle statt der stillen SDK-Ableitung. Damit ist es die vierte Übernahme neben den drei PRs.
- Der `0.7.0`-Eintrag zitiert dafür aber **keine Katalog-ID**. Er verweist auf `bag-health-mcp#51` und `swiss-transport-mcp#25` als Vorlage und nennt sonst nichts; der gesamte CHANGELOG des Repos enthält keine einzige `SEC-`/`ARCH-`/`SDK-`-ID.

Die Empfehlung an die Repos hat damit **zwei verschiedene Formen**, nicht eine: Bei den drei PRs ist eine vorhandene ID falsch und wäre zu korrigieren. Bei `zurich-opendata-mcp` fehlt sie — dort wäre `SEC-024` zu **ergänzen**, und es gibt nichts zu korrigieren. Der v1.3.0-Abschnitt bleibt unverändert; seine Aussage über die drei PRs war und ist richtig, sie war nur nie eine Aussage über alle Übernahmen.

**Ein `SEC-005`-Zitat gibt es in dem Repo trotzdem**, an anderer Stelle und für etwas Drittes: `SECURITY.md` und `SECURITY.de.md` führen in der Hardening-Tabelle die Zeile «TLS — Zertifikatsprüfung standardmässig aktiv; nie deaktiviert (`SEC-005`)». `verify=False` steht in `SEC-005` tatsächlich unter «Common Failures», die Zeile ist also nicht aus der Luft gegriffen — aber sie steht dort nur als Folgeproblem des DNS-Pinnings, nicht als eigenes Kriterium. Ein Server, der nie pinnt, kann diese Zeile nicht erfüllen und auch nicht verletzen.

Damit trägt der Name `SEC-005` im Portfolio drei Bedeutungen: ausgehendes DNS-Pinning (der Katalog), die eingehende Allow-List (die drei PRs) und TLS-Zertifikatsprüfung (dieses `SECURITY.md`). Das ist kein weiterer Befund gegen die Repos, sondern die nachträgliche Rechtfertigung dafür, dass `SEC-005` umbenannt und `SEC-024` aufgemacht wurde.

Reine CHANGELOG-Ergänzung: kein Check angefasst, 90 Checks in 11 Kategorien, 431 Tests unverändert.

### Ergänzt — `SEC-024` bekommt seinen `automated`-Modus

Der Check beschrieb die tragende Probe («richtiger Name, falscher Port») bisher nur als `curl`-Block zum Nachbauen. Es gibt sie fertig: `scripts/rebind_probe.py` im [`mcp-continuous-auditor`](https://github.com/malkreide/mcp-continuous-auditor) bootet das Ziel mit einer selbst gesetzten Allow-List und läuft vier Proben in zwei Durchläufen — ohne Auth und mit gültigem Token. Der Katalog verankert vergleichbare Werkzeuge bereits (`DRIFT-004` → `live_probe.py`, `IDENT-006` → `release_gap.py`); hier fehlte das Muster.

Der neue **Modus 2 (`automated`)** steht vor der Handprobe, die zu **Modus 3** wird; `config_check` rutscht auf **Modus 4**. Inhaltlich neu ist vor allem, was die Ausgänge des Gates für diesen Check bedeuten:

- **`allowed` ist keine Kontrollprobe zum Weglassen.** Was trägt, ist das *Paar* (`wrong-port` abgewiesen, `allowed` angenommen) — zwei Requests, die sich nur im Port unterscheiden. Eine zurückgefallene Loopback-Policy weist beide ab, eine namensweise verglichene Liste nimmt beide an. Das Pass-Kriterium für Evidence 2 ist entsprechend geschärft.
- **Exit `3` ist kein Pass.** Der Gate meldet «nicht konfiguriert» absichtlich als eigene Kategorie, weil er Deployments beobachtet und der Fail-open-Zustand auf `0.0.0.0` dokumentiert ist. Gegen die Pass Criteria dieses Checks ist derselbe Befund ein `fail` — Kriterium 1 verlangt die Verdrahtung. Wer den Exit-Code direkt auf einen Status abbildet, verbucht die Abwesenheit der Kontrolle als bestanden.
- **Exit `2` ist nicht durchgängig `fail`.** Beim `case` `not-attributable` wurde nichts gemessen; das ist `todo`. Ein Fail-Befund daraus wäre erfunden.
- **`not-applicable` ist ein Abgleich, kein Freispruch.** Der Gate leitet die Transporte aus dem Ziel-Checkout ab, `applies_when` aus dem Profil. Widersprechen sie sich, ist das ein eigener Befund.

Dazu zwei Ausführungs-Stolperfallen, die beim Lesen des Skripts sichtbar wurden: Der Gate setzt die Allow-List unter allen Schreibweisen, die ein Ziel lesen könnte — darunter `ALLOWED_HOSTS`, das bei manchen Servern die **Egress**-Liste aus `SEC-021` ist und im Lauf überschrieben wird (Artefakt, kein Befund). Und ein Ziel, das seine Liste im Code pinnt, lässt die Kontrollprobe scheitern; dafür gibt es `REBIND_ALLOWED_HOST`.

Drei Zeilen in «Common Failures», drei Verweise (`OPS-005`, das Skript, die Boot-Harness darunter). Keine Katalog-Änderung: 90 Checks in 11 Kategorien unverändert, `applies_when` unverändert, 431 Tests unverändert.

## [v1.4.1] — 2026-08-01 — Die Familie steht jetzt auch im README

### Ergänzt — die Skill-Familie im Abschnitt «Verwandte Repos»

Der Abschnitt listete nur das Server-Portfolio und die beiden Notion-Tracker. Die Skills, neben denen dieser Katalog existiert, waren nirgends genannt — für das Repo am Ende der Kette die falsche Auslassung.

Aus dieser Richtung ist die nützliche Information, welche Checks welchen Skill-Regeln entsprechen. Die Tabelle trägt das jetzt: `FID-001`–`FID-005` für `mcp-data-fidelity`, und `SDK-006`, `ARCH-013`, `SEC-024` für das neue `mcp-transport-hardening`. Die Zuordnung ist durch Lesen der Check-Dateien belegt, nicht aus den Titeln geschlossen.

Festgehalten ist auch, was der Katalog **nicht** abdeckt, weil das aus Audit-Sicht die interessantere Hälfte ist. Zwei Transport-Hardening-Regeln haben hier kein Gegenstück, und die beiden Fälle sind verschieden:

- Die Regel, dass der Bind die App erreichen muss, ist eine **echte Lücke**. `SEC-016` liegt daneben, adressiert aber den umgekehrten Fall — dort ist `0.0.0.0` der unbeabsichtigte Bind (NeighborJack), dort ein gewollter.
- Die drei Regeln zur Beweisführung (Negativtest-Schärfe, Mutationstest, Harness-Fallen) sind eine **Bereichsgrenze**: Der Katalog prüft, ob eine Kontrolle vorhanden ist, nicht ob ihr Nachweis trägt.

Keine Katalog-Änderung: 90 Checks in 11 Kategorien unverändert, 429 Tests.

`mcp-builder` steht ohne Lizenzangabe in der Tabelle. `anthropics/skills` trägt keine LICENSE-Datei, die GitHub-API meldet `license: null`, und `THIRD_PARTY_NOTICES.md` betrifft Abhängigkeiten. Eine unbelegte Lizenzangabe gehört nicht in ein öffentliches README.

## [v1.4.0] — 2026-08-01 — Zwei Sprachfassungen, und keine Zahl mehr ohne Wächter

Reine Doku- und Test-Änderungen: keine neuen Checks, kein Katalog-Eingriff, 90 Checks in 11 Kategorien unverändert. Das englische `README.md` kommt dazu, die deutsche Fassung zieht nach `README.de.md`, und jede Zahl, die im README steht, hat jetzt etwas, das sie prüft.


### Ergänzt — `## Mitwirken` als eigene Sektion

Die Aussage stand bisher als ein Satz unter `## Kontext` («Pull Requests willkommen — insbesondere für ergänzende Compliance-Layer»). Sie hat jetzt eine eigene Überschrift und benennt die Anatomie, die ein neuer Check mitbringen muss: benannte Quelle, ein Pass-Kriterium, das zwei Auditoren gleich beantworten, ein Remediation-Pfad, ein Aufwands-Indikator. Ein Check ohne Quelle ist eine Meinung, und ein auslegbares Pass-Kriterium macht den Katalog unreproduzierbar — also genau das, was er verhindern soll.

Der Satz in `## Kontext` entfällt, damit die Aussage nur an einer Stelle steht.

### Nachgezogen — `## Status` und der fehlende `v1.3.0`-Tag

Der Status-Abschnitt stand in beiden Fassungen auf **v1.0.0 vom 2. Mai**, drei Releases zurück, mit «10 Helper-Scripts, 255 pytest cases» — tatsächlich waren es 17 und 426. Jetzt v1.3.0, und **ohne die beiden Zählungen**.

Dabei kam heraus, dass `v1.3.0` **nie getaggt war**: Der CHANGELOG führt den Block seit dem 31. Juli, die `--skill-version`-Literale in `SKILL.md`, `audit_init.py` und dem Slash-Command stehen auf `1.3.0`, und `test_skill_version_literals.py` hält sie genau daran fest — nur Tag und Release fehlten, letzter war `v1.2.0`. Vier Angaben, drei davon einig, und die vierte war die einzige, die man von aussen sieht.

Der Tag sitzt auf `5ef54e7`, dem letzten Commit vor den Doku-Änderungen dieses Blocks — also genau auf dem Stand, den der `v1.3.0`-Abschnitt beschreibt, und nicht auf einem späteren, der Dinge enthielte, die dort nicht stehen.

**Warum die Zahlen weg sind.** «10 Helper-Scripts» und «255 pytest cases» erzwang nichts, und beide waren entsprechend gedriftet — dieselbe Mechanik, gegen die `test_readme_counts.py` die Katalog-Zahlen hält. Sie nur zu korrigieren hätte den Zustand um ein paar Monate verlängert, nicht behoben.

Ein Test wäre hier der schlechtere Weg: Eine Testsuite, die ihre eigene Fallzahl festnagelt, wird bei jedem neuen Test rot, ohne dass etwas kaputt ist — und ein Test, der ständig grundlos anschlägt, wird abgeschaltet. Also die Regel, die dieses Repo ohnehin anwendet: Eine Zahl steht dort, wo etwas sie prüft. Die Katalog-Zahlen bleiben (Badge, Kategorien-Tabelle, Total, Provenance — alle gegen `checks/` gesichert), die Skript- und Testzählungen verschwinden. Was sich pro Release ändert, steht im CHANGELOG, wo es hingehört.

Die CI-Matrix bleibt: Sie ist keine Zählung, sondern eine Zusage, und sie steht eine Datei entfernt in `test.yml`.

**Die Versionszeile selbst hängt jetzt am CHANGELOG.** Sie war die letzte unbewachte Angabe im Status — und die, die drei Releases lang falsch stand. `test_skill_version_literals.py` zog die aktuelle Version schon vorher aus der obersten Release-Überschrift, um die `--skill-version`-Literale daran festzuhalten; dieselbe Quelle deckt jetzt auch `**Version:**` in jeder README-Fassung ab. Zwei Anker, ein Wert.

Die Fassungen kommen per `glob("README*.md")` statt aus einer gepflegten Liste — eine dritte Sprachfassung ist damit automatisch abgedeckt, statt still durchzurutschen. Dazu zwei Tests, die den Anker selbst schützen: dass überhaupt eine README gefunden wird (eine leere Parametrisierung ist grün) und dass die Zeile `**Version:** vX.Y.Z` existiert (ein Muster, das nichts findet, ist ebenfalls grün).

Gegengeprobt, beide Richtungen: Status auf `v1.2.0` zurückgedreht → «Status nennt ['1.2.0'], oberster Release im CHANGELOG ist 1.3.0»; Anker in `**Release:**` umbenannt → «keine Zeile `**Version:** vX.Y.Z` gefunden». Beides zurückgenommen, wieder still. 424 → 429 Tests.

### Umgestellt — englisches `README.md`, deutsches `README.de.md`

Dieses Repo war das letzte im Portfolio mit einem einzigen, deutschsprachigen `README.md`. Der Repo-Validator prüft `README.md` aber grundsätzlich als englische Datei — er erkannte deshalb weder `## Mitwirken` noch `## Lizenz` noch den Autor und meldete sie als fehlend. Fünf ERROR und eine WARN, sämtlich Artefakte dieser einen Annahme. Jetzt: **0 ERROR, 0 WARN**, und dieselbe Struktur wie in den drei Schwester-Repos.

Der deutsche Text zieht unverändert nach `README.de.md` (per `git mv`, damit die History dranbleibt), `README.md` ist die Übersetzung. Beide tragen den Sprachumschalter.

Bei der Gelegenheit zwei Dinge nachgezogen, die derselbe Check meldete: Der Autor steht jetzt als Überschrift `## Autor` statt als Fettdruck — Fettdruck sieht gleich aus, erzeugt aber keine Gliederungsebene. Und beide Fassungen haben eine `## Sicherheit`-Sektion, die drei Betriebsfragen benennt: dass `audits/` und `portfolio-logs/` Roh-Output *fremder* Repos enthalten und vor dem Veröffentlichen durchzusehen sind; dass `portfolio.yaml` (ein Inventar) und `NOTION_TOKEN` nie in einen Commit gehören; und dass ein grünes Audit keine Sicherheitszusage ist, weil der Katalog gegen veröffentlichte Best Practices prüft und nicht gegen ein Bedrohungsmodell.

**`test_readme_counts.py` läuft jetzt über beide Dateien — das war der eigentliche Aufwand.** Die Prosa-Muster waren deutsch (`(\d+)\s+Kategorien`, `Checks\s+aus\s+(\d+)`). Auf englischem Text hätten sie nichts mehr gefunden, und ein Muster, das nichts findet, ist grün: Die Tests wären durchgelaufen, während die Drift-Sicherung, für die es diese Datei überhaupt gibt, still ausgefallen wäre. Genau die Fehlerklasse, gegen die `FID` und `DRIFT` im Katalog stehen — hier in den eigenen Tests.

Deshalb: Prosa-Muster je Sprache in einem `PROSE`-Dict, Fixture parametrisiert über beide Fassungen, `LAYER_ROW` case-insensitive. Dazu zwei neue Tests gegen genau diesen Ausfall — `test_prose_patterns_actually_match_something` verlangt, dass jedes Muster in seiner Fassung mindestens einmal greift, und `test_every_readme_is_covered` vergleicht die `README*.md` auf der Platte gegen die Einträge in `PROSE`, damit eine dritte Sprachfassung nicht lautlos ungeprüft bleibt. 6 → 15 Tests in dieser Datei, 417 → 424 in der Suite.

Beim Übersetzen war die Prosa an den Mustern auszurichten: «alle 23 Security-Checks» wird zu «all 23 security checks» — die Zahl steht dort nicht direkt vor «checks», das Muster greift also korrekt nicht. Andernfalls hätte der Test 23 gegen 90 geprüft und wäre zu Recht rot geworden.

**Nicht angefasst:** Die GitHub-Repo-Description bleibt deutsch, und `tools/check_repo_description.py` prüft sie weiterhin mit deutschen Mustern — beides passt zusammen. Wer die Description später auf Englisch umstellt, muss dort nachziehen; der Check schlägt dann laut fehl («Description nennt keine Check-Zahl») und nicht still.

## [v1.3.0] — 2026-07-31 — Zwei Richtungen, alle Pfade, und ein Inventar das nachfragt

**Fünf neue Checks** (`OPS-005`, `SCALE-007`, `SEC-024`, `ARCH-013`, `SDK-006`) — der Katalog wächst von 85 auf **90** —, **vier inhaltlich korrigierte** (`SEC-004`, `SEC-005`, `SEC-016`, `SEC-021`), ein vereinheitlichtes `transport`-Vokabular mit Validator-Gate und ein Inventar-Gate für das Portfolio. Die Einzelheiten stehen in den Abschnitten unten; hier nur, was beim Upgrade zu tun ist.

### ⚠️ Zuerst lesen: `SEC-016` lehrte Code, der auf dem aktuellen SDK nicht startet

Das Pass-Pattern von `SEC-016` (0.0.0.0-Binding-Prevention) zeigte bis zu diesem Release die **mcp-1.x-API**:

```python
mcp.settings.host = host      # unter 2.x: ValueError: "Settings" object has no field "host"
mcp.settings.port = port
mcp.run(transport="sse")
```

Unter `mcp` 2.x trägt `Settings` weder `host` noch `port`. Ein Server, der nach dem dokumentierten Muster gebaut wurde, **startet auf HTTP-Transport gar nicht** — auf stdio fällt es nicht auf, weil dort kein Bind vorkommt.

**Wer `SEC-016` in einem Audit als bestanden geführt hat und das Pass-Pattern übernommen hat, hat ein Problem.** Der Check ist auf `run(transport=…, host=…, port=…)` korrigiert, die alte Form steht jetzt als Fail-Pattern daneben, und die Remediation — die denselben kaputten Code als Fix empfahl — ist mitgezogen. Prüfen lässt es sich in einer Zeile:

```bash
grep -rnE "mcp\.settings\.[a-z_]+\s*=" src/
```

Der neue `SDK-006` deckt diese Klasse vollständig ab; siehe dort.

### Was neu ist

| Check | Severity | Kurz |
|---|---|---|
| `OPS-005` | high (`advisory`) | Pipeline unterscheidet «bestanden» von «nicht gelaufen» |
| `SCALE-007` | medium | Wiederaufnahme abgerissener Streams via `Last-Event-ID` |
| `SEC-024` | high | Inbound Host/Origin-Allow-List — DNS-Rebinding auf den eigenen Endpoint |
| `ARCH-013` | high | Alle Netz-Transportpfade identisch verdrahtet |
| `SDK-006` | high | SDK-Major-Migration vollständig abgeschlossen |

### Was korrigiert wurde

| Check | Art der Änderung | Severity |
|---|---|---|
| `SEC-004` | `applies_when` — Transport-Disjunkt entfernt (Überanwendung zurückgenommen) | unverändert `critical` |
| `SEC-005` | Titel auf «DNS-Rebinding **egress**», `applies_when` erweitert (stdio-only nicht mehr ausgenommen) | unverändert `high` |
| `SEC-016` | Pass-Pattern und Remediation auf die 2.x-API, Notiz zur Host-Allow-List | unverändert `critical` |
| `SEC-021` | FAIL-Pattern-Klarstellung: die Regel gilt für Egress, nicht für Ingress | unverändert `high` |

**Keine Severity eines bestehenden Checks wurde geändert** — `SEC-004` und `SEC-016` stehen unverändert auf `critical`, `SEC-005` und `SEC-021` auf `high`.

**Trotzdem ist ein Re-Audit fällig, und die Regel dafür wurde in diesem Release nachgezogen.** [§Versionierung](SKILL.md#versionierung-des-check-katalogs) Punkt 5 kannte bisher nur die Severity als Auslöser. Dieses Release hatte keine einzige — und trotzdem zwei Fälle, die bestehende Audit-Ergebnisse entwerten:

- **`SEC-005` gilt jetzt für Server, die nie dagegen gemessen wurden.** Die Klausel wurde auf stdio-only-Server mit ausgehenden Requests ausgeweitet. Für die betroffenen Server ist das von einer Severity-Anhebung nicht zu unterscheiden: Ein blockierender Check greift, wo vorher keiner war.
- **`SEC-016` hat die falsche Sache als bestanden ausgewiesen.** Ein «bestanden» aus der Zeit vor der Pass-Pattern-Korrektur belegt nichts — im Gegenteil, wer dem Muster gefolgt ist, hat einen Server, der auf HTTP-Transport nicht startet.

Punkt 5 nennt deshalb ab sofort **drei** Auslöser: Severity angehoben (a), `applies_when` nach oben erweitert (b), Prüfkriterium korrigiert (c). Eselsbrücke: *«Re-Audit, wenn sich geändert hat, wie hart geprüft wird, wer geprüft wird oder worauf geprüft wird.»*

Betroffen sind damit: jeder stdio-only-Server mit `tools_make_external_requests: true` (wegen b), und jeder Python-Server mit Netz-Transport, dessen Audit `SEC-016` als bestanden führt (wegen c). Punkt 4 bleibt unberührt — neue Checks gelten weiterhin nicht rückwirkend.

`SEC-004` ist der Gegenfall: Die Reichweite wurde **verengt**. Das löst kein Re-Audit aus, kann aber Findings aus alten Audits gegenstandslos machen — betroffen wären Server mit Netz-Transport ohne ausgehende Requests.

### Zitate, die nach diesem Release falsch sind

Drei bereits gemergte Portfolio-PRs zitieren im Titel `SEC-005` für eine Kontrolle, die seit diesem Release `SEC-024` heisst — die eingehende Host-Allow-List:

- [`parlament-mcp#29`](https://github.com/malkreide/parlament-mcp/pull/29)
- [`bag-health-mcp#51`](https://github.com/malkreide/bag-health-mcp/pull/51)
- [`swiss-transport-mcp#25`](https://github.com/malkreide/swiss-transport-mcp/pull/25)

Zum Zeitpunkt dieser PRs gab es keine passende ID — genau diese Verwechslung war der Anlass für `SEC-024` und die Umbenennung von `SEC-005`. Die Zitate sind gemergte Historie und niemand muss sie umschreiben; wer die Repos ohnehin anfasst, kann sie bei Gelegenheit nachziehen.


### Hinzugefügt — Inventar-Gate: die Portfolio-Liste behauptet nicht mehr, was es gibt

`portfolio.yaml` ist handgepflegt, und `audit-portfolio.sh` arbeitet genau diese Liste ab. Was nicht darin steht, wird nie auditiert — **und es gibt keine Rückmeldung darüber.** Ein nicht auditierter Server erzeugt keine Zeile, keinen Fehler, keine Lücke im Report. Er ist schlicht nicht da.

Der reale Fall: `openparldata-mcp` liegt verschachtelt im Repo `parlament-mcp`, mit eigener `pyproject.toml`. Jede Aufzählung, die Top-Level-Repos listet, hat ihn übersprungen. Dadurch war er der letzte Server im Portfolio auf dem alten SDK-Major, und unter dem neuen wäre er auf HTTP-Transport gar nicht mehr gestartet. Gefunden wurde er zufällig und spät.

Neu `tools/verify_inventory.py` und `./audit-portfolio.sh --verify-inventory`. **Die Beweislast dreht sich um:** Nicht die Liste sagt, was es gibt — der Checkout wird befragt, und jedes gefundene Server-Manifest (`pyproject.toml`, `package.json`) muss sich einem Listeneintrag zuordnen lassen oder ausdrücklich als Nicht-Server deklariert sein. Alles andere ist ein harter Fehler mit Exit 1.

**Zwei optionale Felder in `portfolio.yaml`:**

- `path:` — wo das Manifest im Checkout liegt, Default `.`. Ein verschachtelter Server bekommt einen eigenen Eintrag mit derselben `repo`-URL und seinem Pfad. Die deklarierten Pfade werden **pro Repo-URL** gruppiert; ohne das meldete das Gate den Eltern-Checkout als Drift, obwohl der verschachtelte Server ordentlich gelistet ist.
- `ignore:` — Glob-Muster für Verzeichnisse, die kein Server sind. Pro Server oder global.

**Keine Heuristik darüber, was ein Server ist.** Ohne Deklaration übersprungen werden nur Vendor- und Cache-Verzeichnisse (`node_modules`, `.venv`, `__pycache__`, `.tox`, `*.egg-info`, …) — das ist keine Aussage über Server, sondern darüber, was Werkzeuge dort ablegen. Test-Fixtures, Beispiele und Tooling-Unterprojekte werden **nicht** geraten: Eine Regel, die `examples/` pauschal für harmlos hält, hätte `openparldata-mcp` genauso übersehen wie die Handliste. Wer weiss, dass es kein Server ist, schreibt es hin.

**Übersprungenes steht im Report.** Ein still übergangenes Verzeichnis wäre dieselbe Fehlerklasse in neuer Verpackung — `OPS-005` beschreibt sie: Was nicht geprüft wurde, sieht aus wie bestanden. Aus demselben Grund ist ein **fehlender Checkout** kein Bestehen, sondern `unverified` mit Exit 1; `--skip-missing` stuft das für Teilläufe herunter, deckt aber echte Drift weiterhin auf.

**Die Begründung steht im Fehlertext, nicht nur im Quelltext.** Wer das Gate rot sieht, liest den `openparldata`-Fall und die zwei Auswege mit. Ein Gate ohne sichtbaren Grund fliegt beim nächsten Aufräumen raus — deshalb steht der Hinweis auch als Abschnitt «BITTE NICHT WEGRÄUMEN» im Modul-Docstring, und ein Test hält fest, dass die Begründung im CLI-Output erscheint.

**24 neue Tests** (`tests/test_verify_inventory.py`), darunter das Fixture, das genau den Anlassfall nachbaut, sowie die Form, die ein echter `audit-portfolio.sh`-Lauf erzeugt: zwei Checkouts desselben Repos, beide mit beiden Manifesten. 385 → 409 Tests.

Hinweis zur Testumgebung: Diese Tests brauchen PyYAML — dieselbe Abhängigkeit, die CI seit je installiert (`pip install pytest pyyaml`). Sie sind bewusst **nicht** mit `importorskip` versehen: Ein Skip, den CI durch eine Installation verhindern könnte, ist nach `OPS-005` kein Skip, sondern eine Lücke.

### Hinzugefügt — `ARCH-013` und `SDK-006`: zwei Fehlerklassen, die beim Import nicht brechen

Der Katalog wächst auf **90 Checks**. `ARCH` auf 13, `SDK` auf 6.

#### `ARCH-013` — Alle Netz-Transportpfade identisch verdrahtet

Die Verallgemeinerung des Hinweises, den `SEC-024` im Remediation-Teil offen gelassen hat. Ein netzerreichbarer Server konstruiert seine ASGI-App fast nie an genau einer Stelle: eigener App-Builder, SDK-servierter `run()`-Pfad, deprecateter SSE-Pfad, `uvicorn --factory`. Die Kontrolle sitzt dann auf einem davon.

Zwei Ausprägungen, in zwei Repos unabhängig aufgetreten:

- **Die Kontrolle hängt an einer fremden Bedingung.** Ein App-Builder wurde nur genommen, wenn Auth **oder** CORS konfiguriert war; sonst servierte das SDK über `run()`. Damit hinge das Scharfschalten einer Sicherheitskontrolle davon ab, ob zufällig ein Auth-Token gesetzt ist — zwei Deployments desselben Images, eines geschützt, eines nicht, und der Unterschied steht in einer Variablen, die von etwas anderem handelt.
- **Der Parametersatz reist unvollständig.** Ein Builder bekam nur `host`, nicht `port`, und defaultete ihn intern. Die Loopback-Einträge der Host-Allow-List nannten dadurch einen Port, den niemand bedient: verdrahtet, aktiv, und trotzdem falsch. Kein Test hat das gesehen, weil der vorhandene Port-Test den Builder mit explizitem Port rief — die Naht davor war ungeprüft.

Eigener Check statt Fussnote in `SEC-024`, weil die Klasse nicht an eine Kontrolle gebunden ist: Dieselbe Lücke entsteht mit Auth-Middleware, Rate-Limiting, Request-Logging oder Tracing. Geprüft wird die **Vollständigkeit der Aufzählung** — eine Struktureigenschaft des Servers.

Eigener Verification-Modus für `uvicorn --factory`, weil der Fehler dort von aussen kommt und im Code unsichtbar ist: uvicorn ruft eine Factory **ohne Argumente** auf. `--host` konfiguriert nur den Listener und erreicht die App nie; die Factory muss den Bind selbst aus derselben Quelle lesen wie `main()`.

#### `SDK-006` — SDK-Major-Migration vollständig abgeschlossen

Der mechanische Teil eines Major-Sprungs ist in einer Stunde erledigt und sieht danach fertig aus. Liegen bleiben die Stellen, die nicht am Import hängen — und die brechen nicht dort, wo getestet wird: Ein Server mit halber Migration importiert sauber, startet auf stdio, besteht die Suite und stirbt beim ersten HTTP-Deployment.

Fünf greppbare Kriterien: Bound am **neuen** Major verankert (`>=2.0.0,<3`) statt als Deckel auf dem alten (`<2` kauft Zeit und ist kein Zielzustand) · keine Importe aus `mcp.server.fastmcp` · keine Zuweisungen an `mcp.settings.<x>` · Annotations in snake_case **gelesen** · jede verschachtelte `pyproject.toml` erfasst, nicht nur die im Root.

**Das vierte Kriterium ist mit einer ausdrücklichen Gegenwarnung versehen.** `readOnlyHint` überlebt unter 2.x als pydantic-**Alias**, das Drahtformat ist unverändert, und nur der *lesende* Zugriff im Python-Code bricht — deshalb findet das ein Test und kein Client. Umgekehrt heisst das: **In TypeScript-Servern ist camelCase der Spec-Feldname und bleibt richtig.** Der Check gilt für `sdk_language == "Python"` und sagt über Node-Server nichts aus; wer danach einen TypeScript-Server auf snake_case «korrigiert», macht ihn kaputt. Das steht so im Check, in den Common Failures und in der Remediation.

`applies_when: 'sdk_language == "Python"'` — dieselbe Form wie `SDK-001` bis `SDK-004`; `SDK-005` drückt seine TypeScript-Bindung spiegelbildlich aus. Kein neues Profilfeld nötig.

#### Nachgezogen

`checks/MANIFEST.txt`, `SKILL.md` §2.1, `README.md`, `docs/roadmap.md` und die Lock-Tests.

Zwei Werte brauchten mehr als das Hochzählen:

- **Die SKILL-Bereichsspalte für `ARCH` von `10–12` auf `10–13`.** 13 lag ausserhalb, `test_category_ranges_contain_actual` wäre rot geworden. Die Spalte dokumentiert eine Erwartung, nicht den Bestand — bei Überschreitung ist die Erwartung veraltet, genau wie der Test sagt.
- **Die Applicable-Schranke in `test_applicability.py` von 51 auf 55.** `SDK-006` hat die alte Grenze exakt ausgereizt (51 von 51). Eine Schranke ohne Luft kippt beim nächsten gewöhnlichen Katalogwachstum und meldet «drift», wo keine ist — damit prüfte sie die Katalog-Grösse statt der Grammatik, also das Gegenteil ihres im Kommentar festgehaltenen Zwecks. Die absolute Grösse ist eine Zeile höher ohnehin festgenagelt.

Severity-Verteilung neu **16 critical · 43 high · 30 medium · 1 low**. 385 Tests.

#### Behoben — ein Zählwert, den der Guard vier Releases lang nicht sah

Beim Nachziehen der Zahlen fiel `README.md:71` auf: «Auswahl der ~30 anwendbaren Checks **aus 86**». Der Wert stand auf 86, während der Katalog über 87, 88 und 90 gewachsen ist.

`test_readme_counts.py` hat ihn nicht gemeldet, weil `PROSE_CHECKS` die Zahl **vor** dem Wort erwartet (`(\d+)\s+Checks`). Hier steht sie dahinter. Nach `SKILL.md` §2.5 ist das kein fehlender Test, sondern ein zu kurz greifender: Reichweite korrigieren, nicht Regel ergänzen. Neu `PROSE_CHECKS_TRAILING` (`Checks\s+aus\s+(\d+)`), geprüft in derselben Schleife.

Gegengeprobt: Zahl auf 86 zurückgesetzt — der Test meldet `README.md:71 nennt 86 Checks, Katalog hat 90`; zurückgenommen — still.

### Geändert — `SEC-024` auf die Portfolio-Belege umgeschrieben, `SEC-005` disambiguiert

Der Katalog bleibt bei **88 Checks**. `SEC-024` wurde im letzten Release aus der SDK-Mechanik heraus geschrieben; jetzt liegt der Befund aus drei realen Nachrüstungen vor, und der Check ist danach neu gefasst.

**Die drei PRs zitieren im Titel alle `SEC-005`** — [parlament-mcp#29](https://github.com/malkreide/parlament-mcp/pull/29), [bag-health-mcp#51](https://github.com/malkreide/bag-health-mcp/pull/51), [swiss-transport-mcp#25](https://github.com/malkreide/swiss-transport-mcp/pull/25) — also eine ID, die etwas anderes prüft. Das ist kein Flüchtigkeitsfehler dreimal, sondern die Folge davon, dass der Katalog zwei verschiedene Angriffe unter einem Namen führte.

**`SEC-005` heisst jetzt «DNS-Rebinding *egress*».** Dazu ein Absatz am Anfang, der die Richtung benennt und auf `SEC-024` als eingehendes Gegenstück verweist. Der Titel kam ausserhalb der Check-Datei nirgends wörtlich vor (geprüft in `README.md`, `docs/roadmap.md`, `reference/best-practices-summary.md`) — nachzuziehen war nichts. In `reference/best-practices-summary.md` stand unter der Überschrift «SSRF / DNS Rebinding» aber nur die ausgehende Hälfte; dort steht jetzt ein Absatz zur eingehenden.

**Was `SEC-024` inhaltlich dazugewonnen hat:**

- **Warum die drei naheliegenden Kontrollen nicht greifen**, als Tabelle. *CORS* nicht, weil die Anfrage aus Browsersicht same-origin ist. Ein *Auth-Token* nicht, weil die angreifende Seite in einem Kontext läuft, der eines hält — belegt in `bag-health-mcp#51` durch einen Test, der festhält, dass ein gültiges `Bearer` einen fremden Host nicht rettet. Die *Egress-Allow-List* (`SEC-021`) nicht, weil sie die Gegenrichtung ist.
- **Vier Eigenschaften des Pass-Patterns**, alle aus den PRs: portgenau (ein Eintrag trägt seinen Port), Loopback bleibt immer drin für Container-Health-Checks, konfigurierte CORS-Origins wandern in die Origin-Liste des Transports — sonst weist der Transport genau die Browser-Clients ab, für die CORS geöffnet wurde —, und `*` wird nicht übernommen, weil Origins literal verglichen werden.
- **Der Fail-open-Zustand ist jetzt als akzeptiert beschrieben, nicht als Fehler.** Die vorige Fassung verlangte einen harten Startabbruch. Das war falsch: Ohne gesetzte Variable bleibt der Schutz auf einem Nicht-Loopback-Bind aus — sichtbar, mit Startwarnung. Eine geratene Liste wäre schlechter als keine, weil auf `0.0.0.0` der erreichbare Name im Prozess unbekannt ist und der Tipp genau das Deployment abweist, das er schützen soll.
- **Evidence 2 ist präzisiert**: nicht «fremder Host wird abgewiesen», sondern **richtiger Hostname, falscher Port**. Der Grund steht im Check: Ein Test gegen `evil.example.com` beweist nichts, weil eine zurückgefallene Loopback-Policy ihn ebenfalls abweist — der Test bestünde, ohne dass die Kontrolle da ist. Nur eine tatsächlich übergebene, portgenaue Liste weist `mcp.example.com:9999` ab. Der Test muss aus seinem eigenen Grund scheitern, nicht aus dem eines Defaults.
- Dazu die Gegenrichtung aus `parlament-mcp#29`: Ein Positiv-Test, der `MCP_ALLOWED_HOSTS` selbst setzt, kann die `host`-Verdrahtung nicht prüfen — bei expliziter Allow-List ist der Kwarg irrelevant. Dort bestand die erste Testfassung deshalb auch mit angewandter Mutation.
- **Warnung zu den Netzpfaden** im Remediation-Teil. In den drei PRs sah das jedes Mal anders aus: ein App-Builder, der nur bei konfiguriertem Auth oder CORS überhaupt genommen wurde (sonst servierte das SDK über `run()`); eine uvicorn-`--factory`, die ohne Argumente aufgerufen wird, sodass `--host` nur den Listener konfiguriert; und ein deprecateter SSE-Pfad neben Streamable HTTP. Wer nur den Pfad verdrahtet, den er vor Augen hat, macht den Schutz davon abhängig, welcher Zweig zufällig greift.

`severity: high` bestätigt, nicht still geändert: `SEC-016` trägt `critical` für die Netzwerk-Exposition und macht für Container eine Ausnahme; `SEC-024` ist die kompensierende Kontrolle für genau diese Ausnahme — eine Verteidigungsschicht, keine Exposition. Dass sie per Default fail-open ist, spricht für ihre Wichtigkeit, macht sie aber nicht zur Exposition selbst.

Keine Zählwert-Änderung: `SEC-024` war bereits im Katalog, `SEC-005` behält seine ID. 385 Tests unverändert.

### Hinzugefügt — `SEC-024`: Die gefährliche Konfiguration ist die unauffällige

Der Katalog wächst auf **88 Checks**, `SEC` auf 24. `SEC-024` prüft die eingehende Host-Allow-List — die Frage, die `SEC-016` offen lässt, sobald es `0.0.0.0` für Container erlaubt.

`SEC-016` endete bei «in Container-Kontexten ist `0.0.0.0` korrekt». Damit ist die Frage «wer darf mich erreichen» aber nicht beantwortet, sondern verschoben: Wer an alle Interfaces bindet, kann sie nicht mehr über das Interface stellen. Sie muss an der eingehenden Anfrage gestellt werden — unter welchem Hostnamen der Server angesprochen werden darf. Ohne das ist er offen für **eingehendes** DNS-Rebinding: Eine beliebige Webseite lässt `attacker.com` auf `127.0.0.1` auflösen und spricht den Server aus dem Browser des Opfers an. Die Same-Origin-Policy hilft nicht — für den Browser ist es dieselbe Herkunft.

**Der eigentliche Befund steckt in der Asymmetrie der beiden Fehlermodi.** Am Quelltext von `mcp` 2.0.0 nachgesehen:

| `host` an den App-Builder | `transport_security` | Ergebnis |
|---|---|---|
| nicht durchgereicht → Default `127.0.0.1` | `None` | Schutz **an** mit Localhost-Allow-List → `HTTP 421` für jeden echten Namen |
| `0.0.0.0` durchgereicht | `None` | Schutz **aus** — jeder `Host`-Header wird angenommen |

Der Auto-Zweig greift ausschliesslich, wenn `host` in `("127.0.0.1", "localhost", "::1")` liegt. Für jeden anderen Wert bleibt `transport_security` bei `None`, und `TransportSecurityMiddleware.__init__` belegt dann ausdrücklich «for backwards compatibility» mit `enable_dns_rebinding_protection=False` vor.

Wer `0.0.0.0` also **korrekt** durchreicht, bekommt einen Server, der startet, antwortet, Health-Checks besteht — und jeden Host-Header akzeptiert. Wer es **vergisst**, bekommt `HTTP 421` und merkt es in der ersten Minute. Der laute Fall ist der sichere, der stille ist der Befund. Dieselbe Asymmetrie, die `OPS-005` für Pipelines beschreibt.

Das prägt die Verification: Modus 2 verlangt beide Richtungen — erlaubter Host `200`, fremder Host `421`. Ein Test, der nur den erlaubten Namen prüft, bestätigt, dass der Server läuft, und kann einen abgeschalteten Schutz nicht von einem funktionierenden unterscheiden.

`high`, nicht `critical`: `SEC-016` trägt bereits `critical` für die Netzwerk-Exposition selbst; dieser Check ist die Verteidigung für den Fall, dass `0.0.0.0` zu Recht gesetzt ist. Zweimal `critical` auf derselben Deployment-Form würde die Stufe entwerten.

`applies_when: 'transport != "stdio-only"'` — dieselbe Klausel wie `SEC-016`, und hier ist die Transport-Bedingung **richtig**: Der Angriff braucht einen HTTP-Listener. Das ist der Gegenfall zu `SEC-004`/`SEC-005`, wo dieselbe Bedingung falsch war, weil dort die ausgehende Seite geprüft wird.

`pdf_ref: "Sec 4.4"` — die eingehende Hälfte von DNS Rebinding; `SEC-004`/`SEC-005` decken unter derselben Referenz die ausgehende ab. Bewusst kein `Custom`: Das hätte `SEC` in die Provenance-Prüfung der eigenen Layer gezogen und eine README-Zeile erzwungen, die 23 von 24 Checks der Kategorie falsch einordnet.

**Platzhalter aufgelöst.** Der Satz «*(Verweis folgt — siehe Aufgabe 2.)*» aus dem letzten Release steht nicht mehr im Katalog; `SEC-016` verweist jetzt namentlich auf `SEC-024`.

**Abgrenzung zu `SEC-021` im Check verankert.** Dort ist «Allow-List aus Env-Var» ein Fail-Pattern — das gilt für Egress. Hier ist die Umgebungs-Konfiguration die geforderte Form, weil der von aussen erreichbare Name im Prozess prinzipiell unbekannt ist. Beide Variablen heissen in der Praxis `ALLOWED_HOSTS`; der Check sagt, wie man sie auseinanderhält.

Nachgezogen: `checks/MANIFEST.txt`, `SKILL.md` §2.1 (Intro 87 → 88, `SEC` 23/23 → 24/24, Total), `README.md` (Badge, vier Prosa-Stellen, `SEC`-Zeile inkl. Severity-Profil `8 critical · 13 high · 3 medium`, Total-Severity `41 high`), `docs/roadmap.md`, plus die Lock-Tests `test_parse_catalog.py` (`SEC: 23 → 24`) und `test_applicability.py` (`len(results) 87 → 88`). Die SKILL-Bereichsspalte `20–25` trägt 24 ohne Anpassung. Das srgssr-Baseline-Profil ist `stdio-only` — die Applicable-Schranke bleibt unberührt. 385 Tests.

### Geändert — `SEC-005`: Geltungsbereich erweitert, stdio-only nicht mehr ausgenommen

Nachzug zu `SEC-004`. Die Klausel lautete `transport != "stdio-only" and tools_make_external_requests == true`; neu gilt `tools_make_external_requests == true`.

**Das ist eine Ausweitung, keine Korrektur** — im Unterschied zu `SEC-004`, wo derselbe Handgriff eine Überanwendung zurücknahm. Hier bekommen Server einen `high`-Check, den sie bisher nicht bekamen:

| `transport` | ausgehende Requests | bisher | neu |
|---|---|---|---|
| `stdio-only` | **ja** | **gilt nicht** | **gilt** |
| `stdio-only` | nein | gilt nicht | gilt nicht |
| `dual` / `HTTP/SSE` | ja | gilt | gilt |
| `dual` / `HTTP/SSE` | nein | gilt nicht | gilt nicht |

Sachlich war die Konjunktion nie haltbar. Der in `SEC-005` beschriebene Angriff läuft vollständig auf der **ausgehenden** Seite: zwei DNS-Antworten für einen Hostnamen, den der Server selbst abruft. Der eigene Transport kommt darin nicht vor. Alle fünf Pass-Kriterien betreffen den ausgehenden Request — DNS-Auflösung einmalig, gepinnte IP in der TCP-Verbindung, `Host`-Header und SNI für TLS, Cert-Validation, ein DNS-Call pro Request. Kein einziges fragt, wie der Server angesprochen wird.

**Nicht zu verwechseln mit eingehendem DNS-Rebinding** — dem Angriff, bei dem eine Webseite den Browser des Opfers auf einen lokal lauschenden Server zeigen lässt. Der *ist* transportabhängig, und er hat eigene Checks: `SEC-016` (0.0.0.0-Binding) und `SDK-004` (CORS). Beide tragen ihre Transport-Bedingung zu Recht. `SEC-005` hatte sie nur geerbt, ohne dass sie zu seinem Angriffsmodell passte.

**Was das für das Portfolio heisst.** Jeder stdio-only-Server mit ausgehenden Requests bekommt am Merge-Tag einen `high`-Check, gegen den er nie gemessen wurde — im Beispielportfolio `zh-education-mcp`, im Test-Baseline-Profil `srgssr` (49 → 50 anwendbare Checks). Bei einem Portfolio aus überwiegend lokal laufenden Servern trifft das die Mehrheit.

`SKILL.md` 2.3 beschreibt für genau diese Lage den Weg über `adoption: advisory`. Er wird hier **bewusst nicht** gegangen: Die Stufe wirkt pro Check, nicht pro Profilsegment. `SEC-005` auf `advisory` zu setzen, würde die Blockierung auch dort aufheben, wo sie heute schon greift — eine Demotion für die Server mit Netzwerk-Transport, die niemand verlangt hat, als Preis für die Schonung der neu erfassten. Die ehrlichere Variante ist, die Ausweitung als solche zu benennen und einen Portfolio-Durchlauf vor dem Release einzuplanen.

Die Umstellung auf `advisory` bleibt eine Zeile, falls ein Durchlauf zeigt, dass der Rückstand zu gross ist.

**Tests:** `TestSsrfScope` läuft jetzt über beide Checks der Familie (`SEC-004`, `SEC-005`) statt nur über `SEC-004` — Verhalten über drei Transportwerte × beide Request-Zustände, plus die strukturelle Prüfung, dass die Klausel `transport` nicht mehr nennt. Der Subset-Test `SEC-005` ⊆ `SEC-004` bleibt; beide Klauseln sind jetzt identisch, und er hält fest, dass sie nicht wieder auseinanderlaufen. Gegengeprobt: alte Klausel eingesetzt → zwei Tests rot, beide auf `SEC-005` benannt. 381 → 385 Tests.

**Beobachtung, nicht geändert:** `SEC-004` und `SEC-005` haben jetzt identische Reichweite, und ihre Pass-Kriterien überlappen an einer Stelle — `SEC-004` verlangt bereits «DNS-Resolution erfolgt einmal, resolved IP wird für den eigentlichen Request verwendet». `SEC-005` sagt dazu selbst, es prüfe das «spezifisch, weil viele SSRF-Implementations DNS-Pinning vergessen». Das ist eine bewusste Doppelung, aber sie erzeugt bei einem Server, der Pinning vergisst, zwei Findings für eine Ursache — die Sorte Überlappung, vor der `SKILL.md` 2.5 warnt. Ob die beiden zusammengelegt gehören, ist eine eigene Frage.

### Behoben — `SEC-004`: SSRF hängt am ausgehenden Request, nicht am eigenen Transport

Die Klausel lautete `transport != "stdio-only" or tools_make_external_requests == true`. Der Transport-Disjunkt zog jeden Server mit Netzwerk-Transport hinein — auch einen ohne einen einzigen ausgehenden Request.

| `transport` | ausgehende Requests | bisher | korrigiert |
|---|---|---|---|
| `stdio-only` | ja | gilt | gilt |
| `stdio-only` | nein | gilt nicht | gilt nicht |
| `dual` / `HTTP/SSE` | ja | gilt | gilt |
| `dual` / `HTTP/SSE` | **nein** | **gilt** | **gilt nicht** |

Nur die letzte Zeile ändert sich, und dort war die alte Antwort falsch. SSRF setzt voraus, dass der Server eine URL abruft, die aus Tool-Argumenten stammt. Wie er selbst angesprochen wird, ist dafür ohne Belang: Ein stdio-only-Server, der URLs fetcht, ist voll exponiert — und war schon vorher erfasst. Ein HTTP-Server ohne ausgehende Requests hat keine SSRF-Oberfläche; jedes der sechs Pass-Kriterien beschreibt dort einen Request, den es nicht gibt.

Neu: `applies_when: 'tools_make_external_requests == true'` — dieselbe Form, die bereits zehn andere Checks tragen (`FID-*`, `DRIFT-*`, `IDENT-001`).

**Ein Fehlalarm auf `critical` ist teuer.** Er kostet Prüfzeit an einem Befund, der keiner ist, und wenn er sich über ein Portfolio wiederholt, gewöhnt er die Leser daran, `critical` zu überblättern. Das ist die Währung, die ein Katalog nicht ausgeben darf. `SKILL.md` nennt den Applicability-Filter genau dafür: «Ohne diesen Filter überfluten irrelevante Findings den Report.»

**Die Netzwerk-Ebene bleibt geprüft.** `SEC-021` (Egress-Allow-List) greift bei `tools_make_external_requests == true or is_cloud_deployed == true`. Die Zuständigkeit für ein Cloud-Deployment lag also nie beim Transport, sondern bei `is_cloud_deployed` — SEC-004 hat sie doppelt und mit dem falschen Feld mitgeführt.

Drei Regressionstests in `tests/test_applicability.py`:

- **Verhalten** — über alle drei Transportwerte × beide Request-Zustände. Der Transport darf das Ergebnis in keiner Richtung beeinflussen.
- **Struktur** — die Klausel darf `transport` nicht mehr nennen. Ohne diesen Test käme eine Formulierung durch, die den Transport führt, ohne das Ergebnis zu ändern (`… and transport != "carrier-pigeon"`); gegengeprobt, dass genau sie nur hier auffällt.
- **Verfeinerung ⊆ Grundfall** — `SEC-005` beschreibt sich im Text als Verfeinerung von `SEC-004`. Solange das dasteht, darf es kein Profil geben, für das die Verfeinerung greift und der Grundfall nicht. Sonst verlangt der Katalog die Härtung gegen DNS-Rebinding von einem Server, dem er die SSRF-Basisprüfung erlässt.

Gegengeprobt: alte Klausel wieder eingesetzt — drei Tests rot; Tarnvariante eingesetzt — der strukturelle Test rot. 376 → 381 Tests.

**Offen, bewusst nicht mitgeändert:** `SEC-005` trägt `transport != "stdio-only" and tools_make_external_requests == true`. Nach derselben Logik ist auch dort der Transport-Teil fragwürdig — ein stdio-only-Server, der URLs fetcht, ist gegen DNS-Rebinding genauso angreifbar. Das wäre aber eine *Ausweitung* auf `critical`-Nachbarschaft und damit eine eigene Entscheidung, keine Korrektur im selben Zug.

### Behoben — `transport`: eine Schreibweise, zwei Vokabulare, vier still verlorene Checks

Der Katalog beschrieb dieselbe geschlossene Werteliste an fünf Orten und kam auf zwei Antworten. `SKILL.md`, `templates/audit-report.md` und jede `applies_when`-Klausel sagten `stdio-only / dual / HTTP/SSE`. `portfolio.example.yaml` und der Slash-Command empfahlen `stdio-only, dual, HTTP, SSE`.

**`HTTP` und `SSE` waren nie eigene Transporte** — sie sind eine zweite Schreibweise für `HTTP/SSE`. Wer der Empfehlung folgte, schrieb einen Wert ins Profil, gegen den keine Klausel je vergleicht.

Der Schaden war messbar, nicht hypothetisch. Ein Profil mit `transport: HTTP`, sonst identisch:

| | anwendbare Checks |
|---|---|
| `transport: HTTP/SSE` | 61 |
| `transport: HTTP` | 57 |

Verloren: `SCALE-002`, `SCALE-003` (beide `high`), `SCALE-007`, `SDK-004`. Gleichzeitig griff jede `transport != "stdio-only"`-Klausel weiter — die `SEC`-Checks liefen also, die `SCALE`-Checks nicht. Halb erkanntes Profil, sauberer Report, kleinerer Katalog als behauptet. Genau der Fall aus `OPS-005`: Was nicht gelaufen ist, sieht aus wie bestanden.

**Warum nichts es gemeldet hat.** `tools/validate_profile.py` trug die Begründung im Docstring: *«It does NOT validate semantics like "is `transport` a valid enum value". That's intentionally out of scope; the canonical evaluator surfaces those mismatches loudly via UnknownFieldError / TypeMismatchError once applies_when runs.»*

Das stimmte nicht, und der Irrtum verdeckte sich selbst. `UnknownFieldError` feuert bei einem unbekannten **Feld**, `TypeMismatchError` bei einem unpassenden **Typ**. Ein unbekannter **Wert** ist ein gewöhnlicher String: `transport == "HTTP/SSE"` gegen `transport: "HTTP"` ergibt schlicht `False`. Keine Exception, keine Warnung, keine Zeile im Report. Die Ausrede, warum nicht geprüft wird, war zugleich der Grund, warum niemand nachsah.

**Behoben:**

- **Kanonisch sind drei Werte** — `stdio-only`, `dual`, `HTTP/SSE`. Der Katalog unterscheidet HTTP und SSE nirgends; eine Aufspaltung hätte jede Netzwerk-Klausel zu einer Vierfach-Disjunktion gemacht, ohne ein einziges Audit-Ergebnis zu ändern. `portfolio.example.yaml` und `.claude/commands/audit-mcp.md` nachgezogen.
- **`ALLOWED_VALUES` in `tools/validate_profile.py`** als einzige Quelle, plus neue Report-Kategorie `enum_mismatch`. Ein unbekannter Wert ist jetzt Exit 1 vor Step 2, mit den erlaubten Werten im `allowed`-Feld — statt eines stillen Filters.
- **Bewusst nicht gepinnt:** `auth_model` und `data_class`. Sie tragen dokumentierte Werte, die kein Check einzeln abfragt (`OIDC`, `Verwaltungsdaten`), abgedeckt von den `!=`-Klauseln. Ein Wert, den niemand vergleicht, ist dort eine Lücke im Katalog, kein Fehler im Profil. `transport` war anders: gleicher Begriff, zwei Schreibweisen.
- **Keine stille Normalisierung.** `HTTP` wird nicht auf `HTTP/SSE` umgeschrieben. Ein Wert, der klammheimlich etwas anderes bedeutet, ist dieselbe Fehlerklasse in neuer Verpackung — die Korrektur ist eine Zeile im Profil bzw. im Notion-Select.

**Neu `tests/test_transport_vocabulary.py`** (7 Tests): Katalog-Literale ⊆ `ALLOWED_VALUES`, jeder erlaubte Wert wird von mindestens einer Klausel tatsächlich abgefragt (ein totes Vokabular-Mitglied lädt genau zu dem Fehler ein, aus dem `HTTP` kam), und alle vier Doku-Orte nennen dieselbe Liste. Jede Prüfung scheitert auch, wenn ihr Muster **gar nichts** findet.

Zwei Details, die beim Schreiben auffielen und im Test stehen:

- Die Klausel-Literale werden **nur aus dem Frontmatter** gelesen, nie aus dem Body. `ARCH-004`, `SEC-006` und `SEC-016` enthalten Python-Beispiele wie `settings.transport == "stdio"` — das ist die Config des *geprüften Servers*, nicht das Audit-Profil. Ein Scan über die ganze Datei hält sie fälschlich für Vokabular-Drift.
- Der Trenner in den Aufzählungen ist ein **umschlossener** Slash: `a / b` trennt, `HTTP/SSE` ist ein Wert. Wer den engen Slash als Trenner liest, schreibt `HTTP` ins Profil — die Verwechslung, die den Fehler überhaupt erzeugt hat.

Gegengeprobt: Drift in Doku, Katalog und Beispielprofil einzeln eingebaut, jedes Mal schlägt der zuständige Test an und schweigt nach der Rücknahme. 357 → 376 Tests.

### Hinzugefügt — `SCALE-007`: Der Reconnect findet die Session und verliert die Antwort

Der Katalog wächst auf **87 Checks**. `SCALE-007` prüft, ob ein Server einen abgerissenen Streamable-HTTP-Stream wiederaufnimmt: `id:` an den SSE-Events, `Last-Event-ID` beim Reconnect, Replay der verpassten Events aus einem Event-Store.

**Erst gegen §2.5 geprüft, dann geschrieben.** `SCALE-001` fragt nach der Transport*wahl*, `SCALE-002` und `SCALE-003` nach der *Affinität* beim Reconnect. Beide Klauseln zu weiten hätte nichts geholfen — die Frage ist eine andere, nicht ein ausgeschlossener Fall. Und die Verification von `SCALE-002` zu erweitern hätte genau das erzwungen, was §2.5 als Signal für einen eigenen Check nennt: ein `oder` in den Pass-Criteria («Sticky Sessions *oder* Event-Store»), das die beiden Hälften als Alternativen ausgibt, obwohl sie unabhängig voneinander nötig sind. Affinität bringt den Reconnect auf die richtige Instanz; Resumability bringt die verpassten Bytes zurück. Sticky Sessions korrekt, `Mcp-Session-Id` gültig, richtiger Pod — und die Antwort auf den laufenden Tool-Call ist trotzdem weg.

Der Abriss ist der Normalfall: Proxy-Idle-Timeouts liegen im Minutenbereich, ein Rolling Deploy beendet den Pod, ein Mobilfunkwechsel wechselt die IP. Genau dann läuft der lange Tool-Call, für den sich Streaming überhaupt lohnt. Für den Client sieht das nicht wie ein Fehler aus, sondern wie ein geschlossener Stream — kein JSON-RPC-Error, kein Statuscode, nichts, woran eine Fehlerbehandlung greift. Der Reflex ist, den Tool-Call zu wiederholen; ohne `ARCH-010` ist das eine zweite Ausführung.

Zwei Punkte, die der Check über das blosse Vorhandensein eines Stores hinaus prüft:

- **Wo der Store liegt.** Ein `InMemoryEventStore` überlebt weder Pod-Neustart noch einen Reconnect auf eine andere Replica — also genau die beiden Fälle, für die Resumability existiert. Geteilter Session-State (`SCALE-002`) neben lokalem Event-Store ist ein inkonsistentes Deployment.
- **Wie weit der Replay reicht.** Event-IDs sind pro Session eindeutig, die Folgen aber pro Stream. Ein Store, der nach ID sucht und alles Jüngere nachspielt, mischt die Antwort eines fremden Requests in die wiederaufgenommene Verbindung.

`medium`, nicht `high`: Die Spec stellt Resumability als **MAY**, und bei lesenden Tools kommt ein wiederholender Client ans Ziel. Degradiert, nicht kaputt — die Kategorie behält damit ihr Profil `3 high · 4 medium`. Keine Adoptionsstufe: `advisory` hebt das Veto auf `critical`/`high` auf, das ein `medium`-Check ohnehin nie hat, und wäre hier Zeremonie ohne Wirkung.

Gegenprobe im Check verankert — einmal mit erfundener `Last-Event-ID` aufrufen. Ein Server, der darauf stillschweigend alles nachspielt, was er hat, hat den Resume-Pfad nicht implementiert, sondern nur einen zweiten Weg zum Vollreplay.

Nachgezogen: `checks/MANIFEST.txt`, `SKILL.md` §2.1 (Intro, `SCALE`-Zeile, Total), `README.md` (Badge, Prosa, Kategorien-Zeile inkl. Severity-Profil, Total-Severity), `docs/roadmap.md` `Stand:`. Dazu die beiden Lock-Tests, die den Bestand hart pinnen: `test_parse_catalog.py::test_category_distribution` (`SCALE: 6 → 7`) und `test_applicability.py` (`len(results) 86 → 87`). Das srgssr-Baseline-Profil ist `stdio-only` und nicht cloud-deployed — die Applicable-Schranke bleibt unberührt. 357 Tests.

### Hinzugefügt — Zwei Regeln zur Audit-Methode (kein neuer Check)

Der Katalog bleibt bei **86 Checks**. Beide Ergänzungen betreffen, *wie* geprüft wird, nicht *was* — sie gehören deshalb in `SKILL.md`, nicht in `checks/`. Die erste ist zugleich ihr eigenes erstes Anwendungsbeispiel.

**§2.5 «Reichweite vor neuer Regel».** Ein Fund, den kein Check gemeldet hat, löst den Reflex aus, einen neuen Check zu schreiben. Häufiger als eine fehlende Regel ist eine vorhandene, die zu eng angewandt wurde. Drei Fragen in fester Reihenfolge: Schliesst `applies_when` den Fall aus? Nennt die Verification nur *einen* Endpoint, *ein* Artefakt? Erst danach: Ist es wirklich eine eigene Prüfdimension?

Beide Ausgänge sind belegt. *Reichweite:* Die Guard-Tests pinnten Katalogzahlen und liessen trotzdem «Zehn Kategorien» über einer Tabelle mit elf Zeilen durch — es fehlte kein Test, der vorhandene reichte nur bis zur Intro-Zeile. *Wirklich neu:* Die Kategorie `FID` entstand an einem Server, der 68 Checks bestanden hatte und den keine der acht damaligen Kategorien nach Datentreue fragte.

Zwei Checks mit teilweiser Überlappung sind schlimmer als einer mit korrekter Reichweite: Sie doppeln das Finding, und wenn der Server die Ursache behebt, bleibt der zweite rot — der Fix sieht aus, als hätte er nicht gewirkt. Gegen den Gegenfehler, den Sammelbehälter-Check, steht ein konkretes Signal: Wenn die Erweiterung ein `oder` in die Pass-Criteria zwingt, das mit dem ursprünglichen Kriterium nichts zu tun hat, ist es ein neuer Check.

**§4.1 Whitespace normalisieren, bevor auf Text geprüft wird.** `assert "not in TERMDAT" in tool.__doc__` schlug fehl, weil das Quellformat zwischen `in` und `TERMDAT` umbricht. Der Docstring enthielt den Satz. Die Prüfung meldete «fehlt».

Falsch-negativ ist hier der teure Fehler: Er führt zu einem Finding, einer Remediation-Empfehlung und einer Änderung an etwas, das bereits stimmte — im schlimmsten Fall zu einem Duplikat des vorhandenen Satzes. Ein Prüfergebnis, das an einem Umbruch hängt, prüft die Formatierung, nicht den Inhalt. Neu mit `re.sub(r"\s+", " ", …)` für Python, `tr` bzw. `rg -U` für die Kommandozeile, einer Liste, was normalisiert werden muss (Docstrings, Fliesstext, YAML-`>`-Blöcke) und was nicht (Code, Einrückung als Syntax, Diffs), und der Gegenprobe: Eine Prüfung, die nach der Normalisierung *immer* zutrifft, hat nur gelernt, alles zu bestehen.

`FID-005` bekommt einen Verweis darauf — dessen `grep`-Begriffe sind bewusst einzelne Wörter, und der Grund dafür stand bisher nirgends.

**Die Guard-Tests waren selbst betroffen.** `INTRO_SIZE` verlangte je ein hartes Leerzeichen zwischen «86», «Checks», «in», «elf», «Kategorien» — die Prosa hätte nur umbrechen müssen, und der Zeilen-Scan hätte die Angabe nicht mehr gefunden. Eine veraltete Zahl stünde dann ungeprüft im Dokument, ohne dass ein Test rot wird. Trenner jetzt `\s+`, dazu `test_no_count_claim_hides_in_a_line_break`: dieselbe Suche ein zweites Mal auf dem geglätteten Text, und weniger Treffer im Zeilen-Scan sind ein Fehlschlag. Gegengeprobt — bei eingebautem Umbruch schlägt der Test an, ohne Umbruch schweigt er. Das ist §2.5 an sich selbst angewandt: kein neuer Check, ein zu kurz greifender bestehender.

Dazu Anti-Patterns 7 und 8, zwei Eselsbrücken und ein Checklisten-Punkt. 357 Tests.

### Hinzugefügt — `OPS-005`: Übersprungen ist nicht bestanden

Der Katalog wächst auf **86 Checks**. `OPS-005` zieht die Linie aus `OPS-004` eine Ebene tiefer: Dort geht es um einen Report, der Gemessenes von Geschlossenem trennt; hier um eine Pipeline, die «bestanden» von «nicht gelaufen» unterscheidet.

Ein Check, der nicht gelaufen ist, sieht in jeder Zusammenfassung exakt aus wie einer, der bestanden hat. Das ist keine Nachlässigkeit im Einzelfall, sondern eine Eigenschaft der Werkzeuge: CI-Oberflächen zeigen Fehlschläge, nicht Abwesenheiten.

Vier Ausprägungen, alle real im Portfolio beobachtet:

1. **Die ganze Suite lief nie.** `mcp-continuous-auditor` hatte über 150 Tests und keinen Workflow, der sie ausführte — `ci.yml` lag als `.yml.template` für Zielrepos. 167 Läufe in der Repo-Historie, kein einziger ein Test.
2. **Tests skippen wegen fehlender Abhängigkeit.** Drei Klassen desselben Repos meldeten `skipped 'fastmcp not installed'`. Die Suite war grün.
3. **`continue-on-error` ohne sichtbare Folge.** Die Abdeckung schrumpft still von Woche zu Woche.
4. **Der Exit-Code kommt vom falschen Befehl.** GitHub Actions führt `run:` unter Linux mit `bash -e` aus, **ohne** `pipefail`. In `python check.py | tail -4` bestimmt `tail` den Exit-Code. Genau das ist hier passiert — beim Verifizieren eines Gates, das korrekt angeschlagen hatte.

- **Erster Check mit `adoption: advisory`.** `OPS-005` geht den in `SKILL.md` 2.3 dokumentierten Weg: Er meldet und blockiert nicht, bis ein Portfolio-Durchlauf zeigt, ob er richtig geschnitten ist. Damit hat der letzte Release eingeführte Mechanismus seinen ersten Kunden — und der Katalog wächst um einen Check, ohne 30+ Server am Tag des Merges rot zu färben.
- **`test_nothing_is_advisory_yet` wird zu `test_advisory_set_is_pinned`.** Statt Leere wird die bekannte Menge festgenagelt: Jede Promotion oder Demotion fällt im Review auf. Dazu ein zweiter Test, der die Stufe davor schützt, zur Ausrede zu werden — höchstens ein Zehntel des Katalogs darf advisory sein.
- **Gegenprobe im Check verankert:** Ein Gate, das nicht scheitern kann, ist Dekoration. `OPS-005` verlangt, es einmal ohne die Abhängigkeit laufen zu lassen.

### Behoben — Guard-Test für Abschnitts-Überschriften

`test_skill_counts.py` prüfte die Intro-Zeile («86 Checks in elf Kategorien»), nicht aber die Abschnitts-Überschrift («### 2.1 Elf Kategorien»). Nach der Ergänzung der Kategorie `DRIFT` stand dort «Zehn», während die Tabelle darunter elf Zeilen hatte — korrigiert wurde das im letzten Release, gesichert ist es erst jetzt.

Neu `test_section_heading_states_category_count`. Der Test scheitert auch, wenn er **gar keine** passende Überschrift findet: Ein Muster, das nach einer Umbenennung ins Leere greift, prüft stillschweigend nichts mehr — dieselbe Fehlerklasse, die `OPS-005` beschreibt.

### Hinzugefügt — Adoptionsstufe `advisory` | `enforced`

Der Katalog hatte bisher nur eine Achse: Severity. Die sagt, **wie schlimm** ein Verstoss ist — aber nicht, **ob der Katalog das Portfolio schon darauf festnageln darf**. Ohne die zweite Achse trifft jeder neue Check am Tag des Merges 30+ Server als rote Pipeline, und so werden Checks zurückgenommen statt übernommen.

Der Anlass war konkret: Bei `FID-003` musste die positive Hälfte — eine Leermenge *soll* einen nächsten Schritt tragen — im promptfoo-Profil graded statt assertiert werden, weil `zurich-opendata-mcp` sie nicht erfüllt hätte. Das war eine Ad-hoc-Lösung für ein strukturelles Problem, dem das Vokabular fehlte.

| Stufe | Konsequenz |
|---|---|
| `enforced` | Ein `fail` auf `critical`/`high` blockiert Production-Readiness |
| `advisory` | Finding wird erzeugt, gezählt, mit voller Severity geführt — blockiert aber nicht |

- **Rückwärtskompatibel per Konstruktion.** Das Feld ist optional und defaultet auf `enforced`. Alle 85 Checks bleiben `enforced`; die Einführung des Mechanismus hat kein einziges Verdikt geändert. Ein Test hält fest, dass derzeit nichts advisory ist — wird er rot, war das eine bewusste Entscheidung und gehört in diesen CHANGELOG.
- **Advisory versteckt nichts.** Das Finding entsteht, trägt seine Severity, erscheint im Report. Nur das Veto entfällt. Eine Stufe, die den Befund unterdrückte statt nur sein Veto, wäre schlimmer als gar keine Stufe.
- **Ein grünes Verdikt verschweigt keine Advisory-Reisser.** `summary.advisory_findings` listet die Checks, die bei `enforced` blockiert hätten; `build_report.py` nennt sie in der Executive Summary auch dann, wenn Production-Readiness erreicht ist. Wer später promoviert, weiss vorher, was rot würde.
- **Der Katalog ist autoritativ, nicht die Ergebnisdatei.** Neu `aggregate --checks-dir`: die Stufe wird aus `checks/` nachgezogen. Ohne das Flag gilt, was in `verification-results.json` steht — und ein fehlendes Feld bekommt dort still den `enforced`-Default. Sichere Richtung, aber es heisst: Eine Advisory-Stufe wirkt nur, wenn der Katalog gelesen wird. Ergebnis-IDs, die der Katalog nicht kennt, werden laut gemeldet und behalten den blockierenden Default.
- **Ein Tippfehler ist ein harter Fehler.** `adoption: advisroy` bricht das Katalog-Parsen ab. Eine stille Demotion wäre die leiseste Art, einen Check zu verlieren.
- **Der Promotionsweg** steht in `SKILL.md` 2.3: als `advisory` mergen, einen Portfolio-Durchlauf auswerten, dann promovieren — die Promotion in den CHANGELOG, nicht in einen Diff, den niemand liest.
- **21 neue Tests** (`tests/test_adoption_stage.py`), in beide Richtungen: dass `enforced` weiter blockiert, dass `advisory` nicht blockiert, dass das Finding trotzdem entsteht, dass der Katalog die Ergebnisdatei überstimmt. 338 Tests grün.

### Behoben

- `SKILL.md` 2.1 trug noch die Überschrift «Zehn Kategorien», während die Tabelle elf Zeilen hatte und das Intro «elf Kategorien» sagte — ein Rest der `DRIFT`-Ergänzung. Die Guard-Tests prüfen die Intro-Zeile, nicht die Abschnitts-Überschrift; diese Lücke besteht weiterhin.

### Hinzugefügt — der sechste Ort: die GitHub-Repo-Description

v1.1.1 schloss mit dem Satz, keine Katalog-Angabe im Repo sei mehr ungesichert. Das stimmte — und liess offen, dass eine davon **ausserhalb** des Repos liegt: die Repository-Description auf GitHub.

Sie war prompt gedriftet. Während der Katalog von 68 über 78 auf 85 Checks in elf Kategorien wuchs, stand dort unverändert «68 Checks · 8 Kategorien». Kein Fehler mit Folgen für ein Audit, aber die erste Zeile, die jemand liest, der das Repo findet. Ein Wert, den nichts erzwingt, driftet — dieselbe Regel, aus der `IDENT-004` entstand, nur eine Ebene ausserhalb der Arbeitskopie.

- **`tools/check_repo_description.py`** holt die Description über die GitHub-API und hält ihre Zahlen gegen den geparsten Katalog. Geprüft werden ausschliesslich die Zahlen, nicht die Formulierung — die gehört der Autorin. Bei Abweichung gibt der Guard den **fertigen korrigierten Text** aus.
- **`.github/workflows/repo-description.yml`** führt ihn aus: nach dem Merge auf `main` (wenn `checks/**` betroffen ist), wöchentlich, und von Hand. Der Befund samt Ersatztext landet in der Job-Summary, nicht nur im Log.
- **`tests/test_repo_description.py`** — 16 Tests.

Der Guard **schreibt nicht**. Repo-Metadaten zu ändern ist ein Eingriff, der einer Person gehört; das Skript benennt die Abweichung und legt den Text daneben.

Drei Entscheidungen:

1. **Kein `pull_request`-Trigger.** Ein PR, der den Katalog wachsen lässt, macht die Description im selben Moment veraltet — und korrigieren kann sie nur ein Mensch in den Settings, nach dem Merge. Ein PR-Gate würde das falsche Ereignis bestrafen und wäre nach zwei Wochen abgeschaltet.
2. **Eine nicht erreichbare API ist kein Bestehen.** Ohne Antwort hat der Vergleich nicht stattgefunden; der Guard meldet `UNKNOWN` und endet mit 1, statt aus dem lokalen Katalog allein «stimmt» zu drucken. Das ist `DRIFT-003` auf den Guard selbst angewandt — und beim Bauen sofort eingetreten: In der Sandbox blockiert der TLS-Proxy `api.github.com`, und der Guard hat korrekt `UNKNOWN` gemeldet statt grün.
3. **Der Vergleich ist eine reine Funktion.** `compare()` nimmt den Description-String entgegen und ist ohne Netz testbar; `fetch()` ist absichtlich die dünnste Funktion der Datei und wird **nicht** gemockt. Ein Mock bildete nur die eigene Annahme über die GitHub-Antwort ab und könnte sie nie widerlegen — die Grenze, an der `DRIFT-004` ansetzt.

Damit hängen sechs Orte am Katalog:

| Ort | Gesichert durch |
|---|---|
| `checks/MANIFEST.txt`, Katalog-Grösse, Kategorien, Severities | `test_parse_catalog.py`, `test_applicability.py` |
| `README.md` | `test_readme_counts.py` |
| `SKILL.md` | `test_skill_counts.py` |
| `docs/roadmap.md` (`Stand:`-Zeile) | `test_roadmap_counts.py` |
| `.claude/commands/audit-mcp.md` (Kategorienliste) | `test_command_counts.py` |
| **GitHub-Repo-Description** | **`repo-description.yml` (ausserhalb des Repos, deshalb Workflow statt Test)** |

### Nachgetragen aus `[Unreleased]`

Die drei folgenden Abschnitte standen zum Zeitpunkt des Tags unter `[Unreleased]` und fehlten deshalb in den ursprünglich veröffentlichten Release-Notes — die beschriebene Arbeit ist aber in `v1.3.0` enthalten (Commits `b011432` und `da17222`, beide Vorfahren des Tags). Hierher verschoben, damit Tag-Inhalt und Notes übereinstimmen; die Release-Notes auf GitHub sind entsprechend nachgezogen.

### Dokumentiert — warum `SEC-005` `enforced` bleibt

Die Reichweiten-Erweiterung aus v1.3.0 hat die Frage aufgeworfen, ob der Check den in `SKILL.md` 2.3 dokumentierten Weg über `adoption: advisory` gehen sollte. Er tut es nicht — und der Grund steht jetzt im Check, nicht nur in einem PR-Kommentar.

Portfolio-Stand zum Zeitpunkt der Erweiterung: **3 Server bisher erfasst, 5 neu erfasst**, Reichweite also 3 → 8. Relativ fast eine Verdreifachung, absolut fünf Server. 2.3 begründet die Stufe mit «30+ Server als rote Pipeline am Tag des Merges» — bei fünf greift diese Begründung nicht.

Ausschlaggebend war die Asymmetrie: Die Stufe wirkt **pro Check, nicht pro Profilsegment**. `advisory` hätte die Blockierung auch bei den drei Servern aufgehoben, wo sie heute schon greift — ein Preis, der gewiss und unsichtbar ist, gegen einen, der ungewiss und laut ist.

Festgehalten sind auch die Umkehrbedingung (ein Durchlauf zeigt, dass alle fünf durchfallen und der Rückstand nicht in einem Sprint abbaubar ist) und die drei Orte, die eine Umstellung berührt. Ohne die Zahlen käme die Frage in drei Monaten wieder — und dann ohne die Zahlen.

Keine Katalog-Änderung: Reichweite, Severity und Adoptionsstufe von `SEC-005` bleiben, wie sie sind. 417 Tests unverändert.

### Behoben — `sdk_language` war Pflichtfeld für sieben Checks und stand nirgends

Sieben Checks fragen `sdk_language` ab (`SDK-001`…`SDK-006`, `IDENT-005`). Das Feld stand weder in `validate_profile.REQUIRED_FIELDS` noch in `portfolio.example.yaml`, noch im Slash-Command, im DSL-Doc oder in der Profil-Tabelle von `SKILL.md` — und `audit-notion-sync.py` hat es nie gesetzt.

**Die Reihenfolge war genau verkehrt.** Nachgemessen mit einem Profil, wie `build_profile()` es erzeugt:

```
validate_profile: consistent=True          ← das Gate lässt es durch
evaluate_catalog: 7 Checks unknown-field   ← erst hier fällt es auf
```

Das Validierungs-Gate existiert, um solche Löcher **vor** Schritt 2 zu fangen. Es war blind, weil das Feld nicht in seiner Liste stand. Der laute Fehlschlag im Evaluator war korrekt — er kam nur zu spät und traf jedes aus Notion gezogene Profil.

Nachgezogen an sechs Orten: `REQUIRED_FIELDS` (15 → 16 Felder), `portfolio.example.yaml`, `.claude/commands/audit-mcp.md`, `SKILL.md` (Profil-Tabelle, Beispielblock, Feldzahl), `docs/applies-when-dsl.md` und `audit-notion-sync.py`. Letzteres liest jetzt eine Notion-Property `SDK-Sprache` mit Default `Python` — dieselbe Konvention, die dort schon für `transport` und `auth_model` gilt.

**Bewusst nicht als geschlossenes Vokabular gepinnt.** Anders als `transport` ist `sdk_language` offen: Ein Server in Go oder Rust trägt eine Sprache, die kein Check abfragt — das ist eine Lücke im Katalog, kein Fehler im Profil, und ein harter Reject würde ein korrekt beschriebenes Profil abweisen. Der Preis ist derselbe Rest-Risiko wie bei jedem offenen Feld: `python` statt `Python` lässt sechs Checks still wegfallen. Ein Test hält die Entscheidung samt Begründung fest, damit eine spätere Umkehr eine bewusste ist.

Fünf Guard-Tests: Feld ist Pflichtfeld · der Katalog nutzt es überhaupt · jeder Wert, gegen den eine Klausel vergleicht, steht in allen vier Doku-Orten · es ist *nicht* in `ALLOWED_VALUES` · `audit-notion-sync.py` setzt es. 409 → 417 Tests.

### Behoben — `SEC-004` und `SEC-005` prüften dasselbe Kriterium doppelt

Seit `SEC-005` auf dieselbe Reichweite wie `SEC-004` erweitert wurde, trugen beide wortgleich dasselbe Pass-Kriterium:

| | Kriterium |
|---|---|
| `SEC-004` | «DNS-Resolution erfolgt **einmal**, resolved IP wird für eigentlichen Request verwendet (kein TOCTOU)» |
| `SEC-005` | «DNS-Resolution erfolgt **einmalig** vor dem HTTP-Request» + «Resolved IP wird für die TCP-Connection verwendet» |

Ein Server, der DNS-Pinning vergisst, erzeugte damit **zwei Findings für eine Ursache** — eines auf `critical`, eines auf `high`. Und nach dem Fix wäre eines davon rot geblieben, weil niemand daran denkt, zwei Checks nachzuführen. Genau der Schaden, den `SKILL.md` §2.5 beschreibt: «Sie doppeln das Finding, und wenn der Server die Ursache behebt, bleibt der zweite rot — der Fix sieht aus, als hätte er nicht gewirkt.»

**Aufgelöst durch Entflechtung, nicht durch Zusammenlegen.** `SEC-004` prüft, ob die aufgelöste IP *erlaubt* ist (HTTPS-Enforcement, Blocklisting); `SEC-005`, ob sie auch die *benutzte* ist (Pinning). Das doppelte Kriterium und die zugehörige Common-Failures-Zeile sind aus `SEC-004` entfernt, beide Checks benennen die Grenze ausdrücklich.

Zusammengelegt wurden sie nicht, weil §2.5 auch die Gegenrichtung kennt: Ein Check muss **in einem Schritt behebbar** bleiben. Blocklisting und Pinning sind getrennt behebbar — ein Server kann die Blockliste korrekt führen und trotzdem zweimal auflösen. Das sind zwei Befunde mit zwei Remediationen.

Das Pass-Pattern von `SEC-004` löst weiterhin einmal auf und verwendet die IP — echter Code macht beides in derselben Funktion. Nur das *Kriterium* liegt jetzt an einer Stelle. Der Unterschied steht im Check, damit ihn niemand für eine Lücke hält.

## [v1.2.0] — 2026-07-30 — Vertrag mit der Quelle, und was davon gemessen ist

Der Katalog wächst von **78 auf 85 Checks** in **elf statt zehn Kategorien**. Severity-Verteilung neu **16 critical · 39 high · 29 medium · 1 low** (v1.1.1: 16 · 34 · 27 · 1).

Beide Zuwächse stammen aus dem Betrieb, nicht aus einer Quelle — dasselbe Muster wie bei `FID` und `IDENT`:

| Zuwachs | Anlass |
|---|---|
| `DRIFT` (5 Checks) + `IDENT-006` | `meteoswiss-mcp`: drei von sechs Tools lieferten nichts, Unit-Tests grün, ein 68-Punkte-Audit bestanden. Gemeldet hat es ein aussenstehender Nutzer. |
| `OPS-004` | Nachlauf zu `termdat-mcp#11`: Eine als Vermutung gekennzeichnete Erklärung stand zwei Tage als Quasi-Ergebnis im Raum — und war falsch. |

Zusammen schliessen sie zwei benachbarte Lücken. `DRIFT` fragt, ob der Vertrag mit der Datenquelle noch gilt und ob überhaupt etwas es bemerken würde. `OPS-004` fragt dasselbe für den Audit-Report selbst: Was davon ist gemessen, was geschlossen, was offen.

Bemerkenswert an beiden Fällen ist nicht der Fehler, sondern wer ihn gefunden hat: in beiden ein Aussenstehender, an einer grünen Testsuite und einem bestandenen Audit vorbei.

### Zur Versionsnummer

Minor, und diesmal ohne Vorbehalt: eine neue Kategorie, sieben neue Checks, keine entfernte oder geänderte Schnittstelle. Wer gegen v1.1.1 auditiert hat, bekommt zusätzliche Befunde, aber keine anderen.

### Hinzugefügt — Neue Kategorie `DRIFT` (Upstream-Vertrag und Testgüte), 5 Checks, plus `IDENT-006`

Der Katalog wächst von 79 auf **85 Checks** in **elf Kategorien**. `DRIFT` entsteht auf demselben Weg wie seinerzeit `FID` und `IDENT`: aus einem einzelnen Vorfall im Betrieb, nicht aus einer Quelle.

**Der Vorfall** (`meteoswiss-mcp`, 30.07.2026): Drei von sechs Tools lieferten nichts — `meteo_current` einen 404 für jede Station, `meteo_forecast` und `meteo_school_check` gar keine Daten. Die Unit-Tests waren grün, ein 68-Punkte-Audit war bestanden, und gemeldet hat es ein aussenstehender Nutzer. Drei unabhängige Ursachen, zwei davon Änderungen bei den Datenquellen:

| Issue | Ursache |
|---|---|
| [#33](https://github.com/malkreide/meteoswiss-mcp/issues/33) | STAC-Item-ID falsch konstruiert — dieselbe URL an drei Stellen dupliziert, Fehlermeldung inklusive |
| [#35](https://github.com/malkreide/meteoswiss-mcp/issues/35) | Open-Meteo hat `/v1/meteoswiss` abgeschafft; die Mocks pinnten die eigene tote Konstante |
| [#37](https://github.com/malkreide/meteoswiss-mcp/issues/37) | Ortsnamen mit Zusatz gar nicht auflösbar |

Die bestehenden Kategorien prüfen, ob ein Server korrekt gebaut ist (`ARCH`, `SDK`, `SEC`), ob er liefert was die Quelle hat (`FID`) und als was er sich ausgibt (`IDENT`). Keine prüfte, **ob der Vertrag mit der Quelle noch gilt und ob überhaupt etwas es bemerken würde.**

- **`DRIFT-001`** (medium) — Endpoint- und Ressourcen-URLs an genau einer Stelle konstruiert. Im Vorfall stand dieselbe falsche URL dreimal im Code; die Fehlermeldung zitierte sie als Beleg und führte die Fehlersuche in die Irre.
- **`DRIFT-002`** (high) — Ein Fallback verengt, erweitert nie. Der Asset-Selektor fiel auf «erstes CSV» zurück und gab Tageswerte ab 1980 als «aktuelle Beobachtung» aus. Wo die Semantik nicht mehr stimmt, ist ein Fehler das bessere Ergebnis: ein Fehler wird gemeldet, ein semantisch falscher Datensatz wird zitiert.
- **`DRIFT-003`** (high) — Kein Test-Assert wird vom Degradationspfad erfüllt. Drei Tests prüften Stichworte, die auch in der Fehlermeldung stehen (`"KLO" in result or "Zürich" in result`); einer prüfte eine Koordinaten-Box, in der auch die *falsche* Gemeinde liegt. Sie liefen grün durch einen Totalausfall.
- **`DRIFT-004`** (high) — Endpoint-Konstanten live verifiziert. Ein `respx`-Mock wird gegen die eigene Konstante registriert; verschwindet der Endpoint upstream, antwortet der Mock unverändert. Die Frage «existiert dieser Endpoint noch» ist prinzipiell nicht gemockt beantwortbar.
- **`DRIFT-005`** (medium) — Live-Tests laufen geplant. `OPS-001` verlangt sie und schliesst sie aus CI aus; damit führt sie niemand aus. Beim ersten Ausführen seit Monaten fielen drei von sechs um.

Dazu in `IDENT`:

- **`IDENT-006`** (high) — Kein Release-Gap zwischen `main` und dem Artefakt. `IDENT-001`–`005` prüfen, ob die gemeldete Version *korrekt* ist; dieser prüft, ob sie *aktuell* ist. Im Vorfall lag der Fix seit drei Tagen auf `main`, während PyPI unverändert das kaputte `0.4.0` auslieferte — CI testet den Branch, nie das Artefakt. Deterministisch prüfbar mit `release_gap.py` aus dem [`mcp-continuous-auditor`](https://github.com/malkreide/mcp-continuous-auditor).

Severity-Verteilung neu **16 critical · 39 high · 29 medium · 1 low** (Stand vor diesem Eintrag: 16 · 35 · 27 · 1).

Hinweis zur Nummerierung: `DRIFT-003` hiess im ersten Entwurf `OPS-004`. Zwischenzeitlich ist auf `main` ein anderer `OPS-004` gelandet («Gemessenes von Geschlossenem trennen»); durch die Verschiebung nach `DRIFT` gibt es keine Kollision.

**Zur Platzierung.** Die fünf `DRIFT`-Checks lagen im ersten Entwurf in `ARCH` und `OPS`, weil sie thematisch dorthin passen. `tests/test_readme_counts.py` hat das zurückgewiesen: Eine Kategorie mit `Custom`-Provenance braucht eine eigene Zeile in der Provenance-Tabelle, und eine gemischte Kategorie kann keine haben, ohne die PDF-Herkunft der übrigen Checks falsch darzustellen. Der Test hat damit eine Design-Entscheidung erzwungen, die richtig ist und die der Entwurf umgangen hätte — genau das, wofür er da ist.

`tests/test_applicability.py`: Obergrenze der Anwendbarkeits-Schranke 45 → 51 (anwendbar gegen das srgssr-Profil: 48 von 85). Alle sechs neuen Checks greifen bei einem Server mit externer Datenquelle; das ist Katalogwachstum, nicht die Grammatik-Drift, gegen die die Schranke schützt.

### Hinzugefügt — `OPS-004`: Gemessenes von Geschlossenem trennen

Der Katalog wächst auf **79 Checks**. `OPS-004` überträgt die Regel aus `FID-003` vom Server auf den Auditor: Ein Audit-Report darf einen unerklärten Rest so wenig für den Leser deuten, wie ein Tool eine Leermenge für das Modell deuten darf.

Anlass ist der Nachlauf zu [`termdat-mcp#11`](https://github.com/malkreide/termdat-mcp/issues/11), und es ist ein Eigenbefund. Nach der Behebung des eigentlichen Bugs blieb eine Differenz — Weboberfläche 12 Einträge, API 7 bei maximalem Recall. Dazu wurde eine plausible Erklärung veröffentlicht: das Web-UI zähle Benennungen statt Einträge, also eine Zähldifferenz. Die Formulierung war als Vermutung gekennzeichnet und trotzdem falsch. Der Melder schickte die zwölf Entry-IDs, alle verschieden; tatsächlich liefert die API zehn davon überhaupt nicht aus, auch nicht beim gezielten Abruf per ID. Die Vermutung stand zwei Tage als Quasi-Ergebnis im Raum. Hätte niemand nachgefragt, wäre sie zur Dokumentation geworden.

- **`checks/OPS-004.md`** — drei Ausprägungen des Musters (Vermutung als Ergebnis, Rest weggerundet, Abwesenheit von Belegen als Beleg), Verifikation über Report-Struktur und Status-Vergabe.
- **`templates/finding.md` und `templates/audit-report.md`** — neuer Pflichtabschnitt **Gemessen / Geschlossen / Offen**. Ohne ihn wäre der Check nicht erfüllbar; die Templates sind der Ort, an dem er praktisch wirkt.
- **Zwei Regeln mit Zähnen.** Bleibt «Offen» leer, steht dort ausdrücklich *keine offenen Punkte* — ein weggelassener Abschnitt ist von einem unbearbeiteten nicht unterscheidbar. Und ein `pass` braucht einen positiven Beleg: Ein leerer `grep` ist nur dann ein `pass`, wenn das Suchmuster nachweislich greifen *würde*, sonst `not_verified`.
- **Eine Technik, die im Ausgangsfall funktioniert hat**, ist als Anforderung kodiert: Jeder offene Punkt trägt **eine** Frage, deren Antwort zwischen den Hypothesen entscheidet. «Entsprechen die 12 Treffer 12 verschiedenen Entry-IDs?» hat den Fall in einer Runde erledigt.
- **Severity `high`, nicht `medium`.** Ein einzelner falscher Befund ist ärgerlich; ein Report, der Vermutungen und Messungen vermischt, macht alle seine Befunde unzuverlässig, weil dem Leser das Unterscheidungsmerkmal fehlt.
- Katalog-Metadaten: `MANIFEST.txt`, Kategorien-Tabellen in `SKILL.md` und `README.md`, Severity-Verteilung neu **16 critical · 35 high · 27 medium · 1 low**.

## [v1.1.1] — 2026-07-30 — Jede Zusage im Repo hat jetzt einen Test

Der Katalog bleibt unverändert bei **78 Checks in zehn Kategorien**. Dieses Release ändert nichts an dem, was der Skill prüft — es schliesst die letzten beiden Stellen, an denen das Repo eigene Angaben nur auf Disziplin stützte.

Damit ist keine Zahl und keine Versionsangabe im Repo mehr ungesichert:

| Ort | Quelle der Wahrheit | Test |
|---|---|---|
| `checks/MANIFEST.txt`, Katalog-Grösse, Kategorien, Severities | Katalog | `test_parse_catalog.py`, `test_applicability.py` |
| `README.md` | Katalog | `test_readme_counts.py` |
| `SKILL.md` | Katalog | `test_skill_counts.py` |
| `docs/roadmap.md` (`Stand:`-Zeile) | Katalog | `test_roadmap_counts.py` |
| `.claude/commands/audit-mcp.md` (Kategorienliste) | Katalog | `test_command_counts.py` |
| `--skill-version` (drei Fundorte) | CHANGELOG | `test_skill_version_literals.py` |

Bewusst ausgenommen bleiben `CHANGELOG.md` und die historischen Stände in `docs/roadmap.md`: Dort ist eine veraltete Zahl die richtige Zahl.

### Zur Versionsnummer

Ein Patch, kein Minor: keine Katalogänderung, keine Verhaltensänderung, nur Absicherung bestehender Zusagen plus ein korrigiertes Doku-Literal. Für Anwender des Skills ändert sich nichts — die Tests wirken im Repo, nicht im Audit.

Die neuen Test-Module sind sichtbare Arbeit, aber keine neue Fähigkeit des Skills. Wer `1.1.0` gegen `1.1.1` vergleicht, soll genau das erwarten dürfen.

### Hinzugefügt — `--skill-version`-Literale an die Release-Version gebunden

Die letzte ungesicherte Versionsangabe, und die einzige, die nicht am Katalog hängt: Quelle ist die oberste Release-Überschrift im CHANGELOG.

Unbewacht ist dieser Wert besonders anfällig, weil er nirgends im Code vorkommt — `audit_init.py` kennt keinen Default ausser `"unspecified"`, die Doku-Beispiele sind die einzige Quelle. Wer den Befehl kopiert, schreibt den dort stehenden String in seine `audit-meta.json`, und daran hängt später, mit welcher Skill-Version ein Befund entstanden ist. Ein falscher Wert fällt nie auf und lässt sich im Nachhinein nicht rekonstruieren.

**`tests/test_skill_version_literals.py`** durchsucht alle `.md`- und `.py`-Dateien nach `--skill-version <version>` und verlangt für jeden Fundort die aktuelle Release-Version. Ausgenommen sind `CHANGELOG.md` (dort ist jede Zahl historisch) und `tests/` (Fixtures brauchen freie Versionen). Zusätzlich geprüft werden die Existenz mindestens eines Fundorts und das Format der Release-Überschrift — ohne beides hinge der Test an einer leeren Quelle und liefe still grün.

### Behoben — dritter `--skill-version`-Fundort war beim v1.1.0-Release übersehen worden

Der Release-Eintrag zu v1.1.0 nennt `SKILL.md` und `.claude/commands/audit-mcp.md` als «die einzige Quelle». Das war unvollständig: Die Usage-Zeile in **`tools/audit_init.py`** trug dieselbe Angabe und stand weiter auf `1.0.0` — ausgerechnet in der Datei, die den Wert entgegennimmt.

Gefunden hat ihn der Test oben beim ersten Lauf. Aufzählungen von Hand sind genau die Fehlerquelle, die er ersetzt; er zählt deshalb alle Fundorte, statt eine gepflegte Dateiliste abzuarbeiten.

### Hinzugefügt — Kategorienliste im Slash-Command gesichert

Die vierte und letzte ungesicherte Katalog-Angabe, und die einzige, deren Fehler das **Verhalten** ändert statt nur eine Anzeige: `.claude/commands/audit-mcp.md` nennt die Kategorien in der Einleitung namentlich. Diese Zeile ist Instruktion, keine Dokumentation — sie sagt Claude, woraus der Katalog besteht, bevor ein einziger Check gelesen wird.

Bis v1.1.0 stand dort «7 Kategorien: ARCH, SDK, SEC, SCALE, OBS, HITL, CH». `OPS` fehlte schon zu v1.0.0-Zeiten, `FID` und `IDENT` kamen danach dazu: drei von zehn unterschlagen, und nichts hat es gemeldet. Korrigiert wurde die Zeile im v1.1.0-Release, gesichert ist sie erst jetzt.

**`tests/test_command_counts.py`** vergleicht die Liste **elementweise** gegen den Katalog, nicht bloss ihre Länge — eine falsche Länge ist der harmlosere Fehler, ein falscher Name der stille. Geprüft werden ausserdem die vorangestellte Zahl gegen die Anzahl gelisteter Einträge, Duplikate in der Liste und die Existenz des Ankers selbst.

Gegen fünf Mutationen geprüft, darunter die historische Regression (`7 Kategorien` mit verkürzter Liste), ein erfundener Kategoriename, eine Zahl die nicht zur Liste passt, ein Duplikat und das ersatzlose Entfernen der Zeile. Jede schlägt an.

Damit ist keine Katalog-Angabe im Repo mehr ungesichert: `checks/MANIFEST.txt`, `README.md`, `SKILL.md`, die `Stand:`-Zeile in `docs/roadmap.md` und der Slash-Command hängen alle am geparsten Katalog.

## [v1.1.0] — 2026-07-30 — Datentreue, Identität und gesicherte Doku-Zahlen

Der Katalog wächst von **68 auf 78 Checks** in **zehn statt acht Kategorien**. Beide neuen Kategorien kamen nicht aus einer Quelle, sondern aus dem Betrieb: `FID` aus einem einzelnen Vorfall an `termdat-mcp`, `IDENT` aus einem Sweep über alle 30 Server des Portfolios. Severity-Verteilung neu **16 critical · 34 high · 27 medium · 1 low** (v1.0.0: 15 · 31 · 22).

Dazu die operative Seite: Release-Vorschläge für auditierte Server, austauschbare Tracker-Backends — und eine Reihe von Stellen, an denen der Skill bisher auf Disziplin statt auf Tests baute.

### Hinweis zum Upgrade

Das Validation-Gate weist jetzt **leere Finding-Dokumente** ab. Ein Audit-Verzeichnis, das unter v1.0.0 `consistent: true` meldete, kann unter v1.1.0 `false` und Exit 1 liefern — nachweislich bei `amtsblatt-mcp` und `swiss-procurement-mcp` mit zusammen 16 leeren Platzhaltern. Das ist die Korrektur eines Gates, das die falsche Frage stellte (existiert die Datei? statt: steht etwas drin?), kann aber bestehende Pipelines rot machen. Wer eine solche Pipeline betreibt, prüft die betroffenen Verzeichnisse vor dem Upgrade mit `python tools/aggregate_results.py validate <audit_dir>`.

### Behoben — veraltete Versions- und Katalogangaben in der Doku

Beim Zusammenstellen des Releases aufgefallen, alle vom selben Typ, den `IDENT-004` beschreibt: eine dokumentierte Version, die nichts erzwingt.

- **`--skill-version "1.0.0"`** stand als Literal in `SKILL.md` und `.claude/commands/audit-mcp.md`. `audit_init.py` kennt keinen Default ausser `"unspecified"` — diese zwei Doku-Stellen sind die einzige Quelle. Wer den Befehl kopierte, schrieb nach diesem Release eine falsche `skill_version` in seine `audit-meta.json`. Auf `1.1.0` gezogen.
- **Der Slash-Command nannte «`mcp-audit-skill v0.5.0`-Katalog (7 Kategorien: ARCH, SDK, SEC, SCALE, OBS, HITL, CH)»** — zwei Majors alt und inhaltlich falsch: `OPS` fehlte bereits in v1.0.0, `FID` und `IDENT` kamen dazu. Der Command instruierte Claude also mit einer Kategorienliste, die drei Kategorien unterschlug. Korrigiert auf zehn; die Versionsangabe entfällt, weil `checks/MANIFEST.txt` die Quelle ist.
- **Die Spaltenüberschrift «Status v0.5.0»** in `SKILL.md` (2.1) trug eine Version, deren Inhalt längst aktuell war. Auf «Status» gekürzt.

Diese drei Stellen sind noch nicht durch Tests gesichert — die Kategorienliste im Slash-Command wäre der nächste Kandidat.

### Hinzugefügt — Stand-Zeile in `docs/roadmap.md` gesichert

Die dritte und letzte Stelle mit einer Katalog-Zahl. Anders als `README.md` und `SKILL.md` darf diese Datei **nicht** als Ganzes geprüft werden: Sie zitiert an mehreren Stellen historische Stände («Der v0.5.0-Katalog mit 68 Checks in 8 Kategorien», «+14 Checks aus Anhang-PDF»), die richtig sind und richtig bleiben sollen. Ein Test über alle Zahlen würde die Historie anmahnen — und wer ihn danach «grün macht», beschädigt sie.

Aktuell zu halten ist genau eine Zeile: die mit `Stand:` beginnende Kopfzeile. **`tests/test_roadmap_counts.py`** prüft nur sie, gegen Anzahl Checks und Anzahl Kategorien. Zusätzlich verlangt der Test, dass es diese Zeile überhaupt gibt — sonst liesse sich der Anker still entfernen und die Prüfung ins Leere laufen.

### Hinzugefügt — SKILL.md-Zahlen gegen den Katalog gesichert

Nach `README.md` jetzt auch `SKILL.md`, die zweite Stelle mit einer Kategorien-Übersicht. Das Format dort ist ein anderes: eine Spalte mit dem erwarteten Bereich («Typische Anzahl Checks», etwa `4–6`), eine mit dem Ist-Stand (`5 / 5 ✅`).

**`tests/test_skill_counts.py`** prüft die Einleitung («78 Checks in zehn Kategorien» — inklusive des ausgeschriebenen Zahlworts), die Kategorien-Tabelle auf Vollständigkeit gegenüber dem Katalog, den Ist-Stand je Kategorie sowie die Total-Zeile.

Dazu eine Prüfung, die über blosses Nachzählen hinausgeht: Der **dokumentierte Bereich muss den Ist-Stand einschliessen**. Wächst eine Kategorie darüber hinaus, ist nicht der Katalog falsch, sondern die Erwartung veraltet — und genau das soll auffallen, statt still zu bleiben.

Ausgenommen sind die Schätzwerte in der Prosa («~50 Checks», «~15–20 Checks» in Schritt 3): Sie beziffern, was nach dem Applicability-Filter typischerweise übrig bleibt, hängen also am Profil und nicht am Katalog. Eine Bindung an `len(catalog)` wäre dort schlicht falsch. Ebenso die Gesamt-Schätzung `~75` in der Total-Zeile, die die Bereichs-Spalte summiert und nicht den Bestand — von ihr wird nur verlangt, dass sie innerhalb der Summe aller Bereiche liegt.

`SKILL.md` war beim ersten Lauf korrekt; der Test wurde gegen vier künstliche Abweichungen geprüft (Einleitung, Ist-Stand einer Kategorie, Bereich, Total-Zeile) und schlägt bei jeder an.

`docs/roadmap.md` wird nur punktuell gesichert — siehe den Abschnitt darüber.

### Behoben — README-Zahlen gegen den Katalog gesichert

Die Katalog-Zählungen leben an drei Orten: `checks/MANIFEST.txt`, den Lock-Tests und der Prosa in `README.md`. Die ersten beiden prüft CI seit je, die dritte war ungesichert — und genau dort blieb beim Hinzufügen von `IDENT` die Aktualisierung aus. Ein Wert, den nichts erzwingt, driftet (derselbe Mechanismus, den `IDENT-003` für Server beschreibt).

**`tests/test_readme_counts.py`** liest die Zahlen aus `README.md` und vergleicht sie gegen den geparsten Katalog: Badge und Alt-Text, Prosa-Erwähnungen (`NN Checks`, `NN Kategorien`) ausserhalb von Tabellen, die Kategorien-Tabelle mit Anzahl **und** Severity-Profil je Kategorie, die Total-Zeile sowie die Layer-Zeilen der Provenance-Tabelle. Ausgenommen sind die beiden PDF-Zeilen der Provenance-Tabelle: Sie beschreiben historische Herkunft, überlappen mit den Layer-Zeilen und summieren sich bewusst nicht zum Total.

Der Test hat beim ersten Lauf zwei Bestandsfehler aufgedeckt, beide älter als `IDENT`:

- **Severity-Profile in der Kategorien-Tabelle** stimmten bei fünf von zehn Kategorien nicht mit dem Katalog überein — `ARCH` (war `1 critical · 7 high · 4 medium`, ist `2 critical · 3 high · 7 medium`), `SEC` (war `14 critical · 8 high · 1 medium`, ist `8 critical · 12 high · 3 medium`), `OBS`, `HITL` und `CH`. Die Spaltensummen ergaben entsprechend nie die ausgewiesene Total-Zeile. Nur die Anzahl-Spalte war durchgehend korrekt.
- **Provenance-Tabelle** hatte keine Zeile für den Identitäts-Layer, obwohl der Fliesstext darüber bereits von «drei eigenen Layern» spricht. Ergänzt; der Test verlangt jetzt für jede Custom-Kategorie eine Zeile.

Dieselbe Auslassung betraf die reinen Zählungen: Badge, Header, Provenance-Fliesstext, Workflow-Schritt und Feature-Liste in `README.md` sowie die Stand-Zeile in `docs/roadmap.md` standen weiter auf 73 Checks in 9 Kategorien. Nachgezogen; die README-Zahlen hält ab jetzt `test_readme_counts.py`.

### Hinzugefügt — Neue Kategorie `IDENT` (Identität und Versionstreue), 5 Checks

Der Katalog wächst von 73 auf **78 Checks** in **zehn Kategorien**. `IDENT` schliesst eine Lücke, die dieselbe Form hat wie seinerzeit `FID`: Alle bisherigen Kategorien prüfen, ob ein Server korrekt gebaut ist und liefert, was die Quelle hat. Keine prüfte, **als welche Version er sich nach aussen ausgibt**. `ARCH-012` erwähnt `importlib.metadata`, betrifft aber die MCP-Protokollversion des SDK, nicht die Version des Servers selbst.

Anlass war ein Sweep über alle 30 Server des Portfolios am 2026-07-29. Ausgangspunkt: `swiss-environment-mcp` hatte von v0.2.0 bis v0.5.0 gegenüber jedem Upstream `swiss-environment-mcp/0.2.0` gemeldet — über drei Releases hinweg, ohne dass etwas brach.

| ID | Titel | Severity | Befund im Sweep |
|---|---|---|---|
| `IDENT-001` | User-Agent aus den Paket-Metadaten, nie als Literal | high | 12 / 30 Server, davon 4 mit falscher Major-Version |
| `IDENT-002` | `__version__` aus der installierten Distribution | medium | 20 / 30 Server |
| `IDENT-003` | Werte, die die Pipeline überschreibt, brauchen einen eigenen Check | medium | 4 / 30 Server |
| `IDENT-004` | Dokumentierte Versionen erzwingen | low | 17 / 30 Server, grösster Abstand 16 Minor-Versionen |
| `IDENT-005` | Fallback-Version darf nicht wie ein Release aussehen | medium | 1 / 30 Server |

Die Checks tragen zusätzlich die **Methodik-Lehren** aus dem Sweep, weil dort die eigentlichen Fehler passierten: eine zeilenweise Suche nach dem Schlüsselwort verfehlt mehrzeilige Konstanten (`swiss-electricity-mcp` sendete nach einem bereits gemergten Fix weiter `0.2.0`); ein Check, der beim ersten Befund abbricht, verdeckt den schwereren; die Fallback-Erkennung gehört an das lokale `+`-Segment statt an einen festen Marker-String.

### Geändert — Katalog-Grösse in Tests abgeleitet statt festgenagelt

Fünf Tests scheiterten am Katalogwachstum, weil sie die Anzahl Checks als Literal führten. Wo die Zahl reine Wartungslast war, wird sie jetzt abgeleitet:

- `test_count_matches_manifest` vergleicht gegen `manifest_count` — der Test prüft damit, was sein Name sagt.
- `test_manifest_consistent_with_catalog` vergleicht `manifest_count` gegen `catalog_count`.
- `test_severity_distribution_known_set` summiert gegen `len(catalog)`.

Bewusst fixiert bleiben `test_category_distribution` (spiegelt die Tabelle in `SKILL.md`, eine Änderung soll auffallen) und `test_srgssr_profile_count` (dokumentiert die Pinning-Absicht ausdrücklich). Deren Zahlen sind nachgezogen: 73 → 78.

Die Obergrenze der anwendbaren Checks im srgssr-Profil steigt von 40 auf 45. Alle fünf `IDENT`-Checks sind für dieses Profil anwendbar (36 → 41); das ist Katalogwachstum, nicht die Grammatik-Drift, gegen die die Schranke schützt.
### Behoben — Validation-Gate akzeptierte leere Finding-Dokumente

`aggregate_results.py validate` prüfte, ob pro erwarteter Check-ID eine Datei in `findings/` **existiert** — nicht, ob sie etwas enthält. Ein Verzeichnis voller Null-Byte-Dateien meldete `consistent: true`.

Aufgefallen ist das an einem realen Doppelfall: ein Carry-forward-Schritt schrieb über zwei Audit-Läufe hinweg **16 Findings als leere Platzhalter** (11 in `amtsblatt-mcp`, 5 in `swiss-procurement-mcp`). Die älteren Läufe benennen Findings `<ID>-<slug>.md`, das Skript suchte ein blankes `<ID>.md`, fand nichts und legte einen Stub an, den es nie füllte. Beide Läufe passierten das Gate, und beide `SECURITY.md` verwiesen auf diese Verzeichnisse als Beleg für die offene Findings-Menge.

Ein leeres Finding-Dokument ist schlimmer als ein fehlendes: ein fehlendes fällt durchs Gate, ein leeres kommt durch und sagt einem Leser nichts über eine Findung, die offen ist.

- `validate_findings_persistence()` zählt jetzt Nicht-Whitespace-Zeichen pro Check-ID und meldet zu dünne Dokumente in einem neuen Report-Feld `empty`; `consistent` wird dadurch `false` und der CLI-Exit 1.
- Neuer Parameter `--min-substance` (Default 1) — fängt per Default nur den eindeutigen Fall. Bewusst nicht höher vorbelegt: ein knappes Finding ist legitim, und ein Guard, der Fehlalarm schlägt, wird umgangen.
- Existieren mehrere Dateien zu einer ID (`<ID>.md` neben `<ID>-<slug>.md`), zählt die grösste. Sonst würde ausgerechnet das Layout durchfallen, das der Carry-forward-Bug erzeugt hat, während er behoben wird.
- Vier Tests, drei davon mutationsgeprüft: die Substanz-Prüfung zu entfernen lässt sie fallen, der Negativkontroll-Test (echtes Dokument neben verirrtem Stub) bleibt korrekt grün.

Rückwärtskompatibel: die Signatur bekommt nur einen Parameter mit Default, alle 18 bestehenden Audit-Läufe in den beiden Portfolio-Repos validieren unverändert.

### Hinzugefügt — Neue Kategorie `FID` (Datentreue), 5 Checks

Der Katalog wächst von 68 auf **73 Checks** in **neun Kategorien**. Die neue Kategorie `FID` (Data Fidelity) schliesst eine Lücke, die ein realer Portfolio-Vorfall sichtbar gemacht hat: Alle bisherigen acht Kategorien prüfen, ob ein Server **korrekt gebaut** ist. Keine prüfte, ob er **liefert, was die Quelle hat**.

Anlass war [`termdat-mcp#11`](https://github.com/malkreide/termdat-mcp/issues/11). Der Server sendete `ClassificationIds` nur bei explizitem Aufruf; die TERMDAT-API schränkt eine ID-lose Suche auf `VARIA` ein — eine von 23 Klassifikationen. Jede Default-Suche lief damit gegen ein Dreiundzwanzigstel des Bestands und meldete das Ergebnis als gewöhnliche Leermenge. Der Server hatte das Audit mit 68 Checks bestanden. Gefunden hat den Fehler ein User mit dem offiziellen Web-UI daneben.

| ID | Titel | Severity |
|---|---|---|
| `FID-001` | Scope-Defaults: Filter-Parameter explizit senden, nie erben | critical |
| `FID-002` | Recall-Ground-Truth: Referenzqueries gegen die offizielle Oberfläche | high |
| `FID-003` | Leermenge von Abwesenheit unterscheidbar — keine Konfabulations-Einladung | high |
| `FID-004` | Parameter-Gruppen vollständig senden — Teilmengen erben Server-Defaults | medium |
| `FID-005` | Query-Syntax in der Tool-Description, nicht im README | medium |

Zwei Eigenheiten der Kategorie, die bei der Katalogpflege relevant sind:

- **`FID-001` und `FID-002` sind nicht per `code_review` verifizierbar.** Man sieht dem Code nicht an, dass ein *fehlender* Parameter Schaden anrichtet — der Beleg liegt in der Parameterbeschreibung der Spec und im Live-Vergleich gegen Ground Truth. Beide Checks führen `runtime_test` als Pflichtmodus. Das ist der erste Katalog-Teil, bei dem statische Analyse strukturell nicht ausreicht.
- **`FID-003` behandelt die Tool-Description als Halluzinations-Oberfläche.** Im gemeldeten Transkript hat das Modell die Leermenge mit dem hauseigenen Caveat «an empty result usually means the term is out of scope» kombiniert und eine erfundene Antwort produziert. Eine Formulierung, die eine Leermenge erklärt, erzeugt Konfabulation zuverlässiger als gar keine Formulierung.

Alle fünf Checks gelten bei `tools_make_external_requests == true`, also für jeden Server, der eine Upstream-Datenquelle abfragt — im Portfolio praktisch alle.

- **Katalog-Metadaten:** `checks/MANIFEST.txt` auf 73 IDs, Kategorien-Tabellen in `SKILL.md` (2.1) und `README.md` um `FID` ergänzt, Severity-Verteilung neu **16 critical · 33 high · 24 medium**
- **Tests:** hartcodierte Katalog-Zählungen in `tests/test_parse_catalog.py` und `tests/test_applicability.py` auf 73 gehoben, `FID: 5` in die Kategorien-Verteilung aufgenommen (297 Tests grün)

### Hinzugefügt — Release-Automatisierung für auditierte Server (Schritt 7)

Nach den Audit-/Remediation-Schleifen schlägt der Skill jetzt automatisch einen versionierten Release des **auditierten MCP-Servers** vor (nicht des Skill-Repos), inklusive CHANGELOG-Eintrag und GitHub-Release-Draft.

- **`tools/propose_release.py`** — `propose`-Modus generiert Vorschlag (semver-Bump, CHANGELOG-Entry, Tag- und Release-Befehle) und modifiziert nichts; `apply`-Modus schreibt CHANGELOG, committet, erzeugt annotated git tag und optional einen `gh release --draft`. Pusht **nie** automatisch — Maintainer-Verantwortung.
- **Production-Ready-Gate** — `propose`/`apply` weigern sich, wenn `summary.production_ready == false`. `--force` existiert für dokumentierte Hotfix-Eskalationen.
- **Versions-Detection** — liest `pyproject.toml`/`package.json`/letztes git-Tag (in dieser Reihenfolge); ändert Version-Strings in den Manifesten **nicht** (Bump-Konvention liegt beim Projekt).
- **CHANGELOG-Integration** — `## [Unreleased]`-Block bleibt erhalten; neue Einträge werden direkt darunter eingefügt. Audit-Metadaten (run-id, skill_version, catalog_hash, by_status) werden im Eintrag persistiert für Audit-Trail.
- **SKILL.md Schritt 7** + **Slash-Command Schritt 7** dokumentieren den verbindlichen Vorschlag-Bestätigung-Apply-Workflow. Slash-Command darf Apply **nur nach explizitem OK** des Users ausführen.
- **23 neue pytest cases** (`tests/test_propose_release.py`).

### Hinzugefügt — Pluggable Tracker-Backends (Notion + CSV)

Der bisherige `audit-notion-sync.py` band den Skill an Notion. Neue Abstraktion erlaubt anderen Datenbanken-Backends, damit alle Auditoren den Skill nutzen können — nicht nur die mit Notion-Workspace.

- **`tools/tracker_sync.py`** — pluggable Backend-Layer mit gemeinsamer `TrackerBackend.get/update/list_all`-Schnittstelle. Aktuelle Adapter: `csv` (zero-deps, Default) und `notion` (wraps die existierende API). Backend-Wahl via `--backend` oder `MCP_AUDIT_TRACKER_BACKEND`-Env.
- **CSV-Backend** — schreibt `tracker.csv` mit kanonischen Spalten (`server_name`, `audit_status`, `findings`, `last_audit_run`, `last_audit_at`, `production_ready`, `released_version`, `notes`). Datei wird beim ersten Schreibzugriff samt Header erzeugt; Updates merge-tolerant.
- **Notion-Backend** — selbe Field-Semantik, mappt auf existierende Tracker-Properties plus optional `Released Version`/`Production Ready`/`Last Audit Run/At`. Felder, die in Notion fehlen, werden ignoriert ohne Drama.
- **`--from-summary`** — zieht `findings`, `production_ready`, `last_audit_run`, `last_audit_at` direkt aus `summary.json` (Single-Source-of-Truth, kein Re-Counting). Ersetzt die manuelle `jq`-Pipeline aus dem alten Workflow.
- **SKILL.md Schritt 5.2 + 7.3** dokumentieren beide Backends; Anleitung zum Hinzufügen weiterer Adapter (Airtable, Google Sheets) enthalten.
- **19 neue pytest cases** (`tests/test_tracker_sync.py`).

Test-Total: 255 → 297.

---

## [v1.0.0] — 2026-05-02 — Production-Ready Reproducibility

Erstes stabiles Release nach dem Reproduzierbarkeits-Hardening, das aus dem ersten realen Audit-Lauf (`srgssr-mcp`, 2026-04-30, PowerShell auf Windows) hervorging. Alle 11 Issues aus dem Retrospektiv (#6–#16) sind geschlossen, inklusive vollständiger Behebung des damals entdeckten Catalog-Bugs (Listen-vs-String-Vergleich in 9 Checks).

### Highlights

- **10 dedizierte Helper-Scripts unter `tools/`** ersetzen Inline-Heredocs, die auf Windows Git Bash unzuverlässig waren.
- **Kanonischer DSL-Evaluator** für `applies_when` mit handgeschriebenem recursive-descent Parser — kein `eval()`, deterministisch reproduzierbar, strict-typed.
- **Single-Source-of-Truth-Aggregator** für Status-Counts und Findings-Persistenz, mit Validation-Gate vor Audit-Abschluss.
- **Cross-Platform-Härtung** — UTF-8-Stdio-Force, POSIX↔Windows-Pfad-Konvertierung, CRLF-tolerante Frontmatter, `.gitattributes` mit `eol=lf`.
- **CI-Pipeline** auf GitHub Actions: pytest auf Ubuntu + Windows × Python 3.11 + 3.13.
- **255 pytest cases** über 11 Test-Files, inkl. Regression-Tests die den exakten srgssr-Bug reproduzieren.
- **Deterministische Run-IDs** im Format `YYYY-MM-DDTHHMMSS-<offset>-<server>` mit Catalog-Hash als Reproduzierbarkeits-Anker in `audit-meta.json`.

### Hinzugefügt — Profile-Validation-Gate + ISO-Run-ID (Issues #14 und #15)

Zwei P2-Quality-of-Life-Verbesserungen aus dem ersten realen Audit-Lauf, kombiniert in einem PR.

**Issue #14 — Profile-Placeholder-Detection:** Im ersten Audit hat der User versehentlich das Template mit `...`-Werten reingepastet. Claude hat das durch Defensive-Behavior abgefangen, aber das war Eigeninitiative, nicht Skill-Spec. Jetzt verbindlich:

- **`tools/validate_profile.py`** prüft Profile gegen `...`, `<placeholder>`, `<TODO>`, `TODO`/`FIXME`/`XXX`, leere Strings, `null`, leere Listen — plus Pflicht-Felder + Type-Mismatches (bool wo String, list wo String, etc.). 17 Placeholder-Patterns erfasst.
- **SKILL.md Step 1.3** dokumentiert das Gate als verbindlich vor Step 2.
- **Slash-Command** ruft den Validator vor dem Catalog-Load auf.

**Issue #15 — ISO-Run-ID mit Timezone:** Im ersten Audit hat `date +%Y-%m-%d` `2026-04-30` zurückgegeben, obwohl der lokale Kalendertag `2026-05-01` war (UTC-Container-Drift). Output-Verzeichnis hatte falsches Datum, Re-Audits am gleichen Tag würden kollidieren.

- **`tools/audit_init.py`** generiert deterministische Run-IDs im Format `YYYY-MM-DDTHHMMSS-<offset>-<server>` (z.B. `2026-05-02T091245-Z-srgssr-mcp` oder `...+0200-...` für CEST). Bei Sekunden-genauer Kollision: automatisches `-2`/`-3`-Suffix auf das Verzeichnis (Run-ID bleibt logisch identisch).
- **`audit-meta.json`** wird beim Audit-Start initialisiert mit `started_at` (ISO mit TZ), `timezone_offset`, `skill_version`, `catalog_hash` (SHA-256 aller `*.md` + `MANIFEST.txt` — Reproduzierbarkeits-Anker). `agent_runs[]` (Issue #12) hängt sich daran an.
- **SKILL.md Step 0.4** dokumentiert das verbindliche Init-Helper.
- **Slash-Command Step 0** ruft `audit_init.py` auf, ersetzt `date +%Y-%m-%d`-Pattern.

60 neue pytest cases (`tests/test_audit_init.py`: 24, `tests/test_validate_profile.py`: 36). Test-Total: 195 → 255.

### Geändert — `is_cloud_deployed`-Flag ersetzt 9 broken `deployment`-Checks (Issue #16)

Der canonical evaluator (Issue #6) hatte 9 Checks identifiziert, die das Listen-Feld `deployment` mit einem String-Literal verglichen — `deployment != "local-stdio"`. Im alten ad-hoc-Evaluator (Python `eval`) lieferte das immer `True` (`["x"] != "x"` ist in Python immer wahr), wodurch die Checks fälschlich für jeden Server als anwendbar galten. Jetzt strukturell behoben.

**Entscheidung (Option C aus Issue #16):** Neues Profil-Feld `is_cloud_deployed: bool`, abgeleitet aus dem `deployment`-Listen-Feld (`true` iff mindestens ein Eintrag ungleich `local-stdio`). Vorteile: explizite Intention, kein DSL-Change, gleichlautend zu `write_capable`/`uses_sampling`.

- **9 Check-Files migriert:** `OBS-005`, `OBS-006`, `SCALE-003`, `SCALE-004`, `SCALE-006`, `SEC-014`, `SEC-015`, `SEC-021`, `SEC-022` — `applies_when` von `deployment != "local-stdio"` auf `is_cloud_deployed == true` umgestellt
- **`audit-notion-sync.py build_profile`** leitet `is_cloud_deployed` automatisch aus `deployment` ab — Notion-Tracker bleibt unverändert (single source of truth: `Deployment`-Multi-Select)
- **`portfolio.example.yaml` + `SKILL.md`** dokumentieren das neue Feld
- **`docs/applies-when-dsl.md`** Anti-Pattern-Sektion aktualisiert: list-vs-string-Anti-Pattern explizit auf `is_cloud_deployed`-Lösung verwiesen
- **Tests:** `KNOWN_BUGGY_DEPLOYMENT_COMPARISON`-Set entfernt (nun leer); neue `TestIsCloudDeployedFlag`-Klasse mit 5 Cases für die Flag-Semantik; `test_no_check_compares_deployment_list_to_string_literal` als Regression-Sweep über alle 68 Checks; neuer `tests/test_notion_sync.py` (7 Cases) verifiziert die Notion-Sync-Derivation
- Test-Total: 181 → 195

### Geändert — Schema-Migration `write_access` → `write_capable` (Issue #13)

Der Skill hatte zwei parallele Profil-Felder für dieselbe Frage "schreibt der Server?": `write_access: "write-capable"` (Enum-String) und `write_capable: bool`. Damit hing die Applicability eines Checks davon ab, welche Variante das Profil zufällig setzte. Issue #6 (canonical evaluator) hat das offengelegt; jetzt aufgeräumt.

**Entscheidung:** `write_capable: bool` ist das kanonische Feld (kürzer, eindeutig boolesch, konsistent mit `uses_sampling: bool`, `tools_make_external_requests: bool`). `write_access` ist deprecated und wird vom Evaluator als `UnknownFieldError` geflaggt — keine stille Backwards-Compatibility, weil das exakt die "loud failure"-Philosophie aus Issue #6 verletzt hätte.

- **`checks/HITL-005.md`** migriert: `write_access == "write-capable"` → `write_capable == true`
- **`SKILL.md`** Profil-Beispiel und Schema-Hinweis aktualisiert; klargestellt, dass das Notion-Tracker-Select `Schreibzugriff` durch `audit-notion-sync.py` automatisch zu `write_capable: bool` gemappt wird (Notion-UX bleibt unverändert)
- **`tests/test_applicability.py`** — neue Klasse `TestWriteCapableSchemaMigration` mit 5 Cases: kein Check nutzt `write_access` mehr, HITL-005 nutzt das neue Feld, korrekte Applicability bei `write_capable=true/false`, Legacy-Profile werden laut abgelehnt
- Test-Total: 176 → 181

### Hinzugefügt — Task-Agent-Validation-Gate (Issue #12)

Im ersten realen Audit hat ein Task-Agent mit `Done (68 tool uses · 0 tokens · 2m 20s)` zurückgegeben — vollständiger stiller Fehlschlag. Der Skill hat das nicht erkannt, Claude hat manuell weitergemacht und das Problem ad hoc kompensiert. Bei einem unbeaufsichtigten Audit wäre das stiller Datenverlust gewesen.

- **`tools/verify_raw_outputs.py`** — verifiziert, dass alle erwarteten Check-IDs eine nicht-leere Output-Datei in `raw/` haben. Catches die Empty-Placeholder-Files via `--min-bytes`-Threshold. Exit 0/1/2.
- **`tools/agent_run_log.py`** — appendet pro Task-Agent-Aufruf einen Eintrag in `audit-meta.json` mit Tool-Uses, Tokens, Duration, Expected/Satisfied/Incomplete-IDs und einer 3-State-Klassifikation (`ok`/`empty`/`incomplete`). `summary`-Subcommand gibt Coverage-Aggregate.
- **Drei-State-Klassifikation** — `empty` (Tokens=0, hard fail), `incomplete` (Tokens > 0 aber IDs fehlen), `ok`. Empty hat Vorrang, weil 0 Tokens immer auf einen Agent-Fehlschlag hindeutet.
- **Retry-Policy in SKILL.md Step 4.5** — bei `incomplete`/`empty` max. 2 Retries nur für die fehlenden IDs (`--retry-of <run_index>`-Kette in audit-meta.json). Danach harter Abbruch.
- **37 neue pytest cases** — `tests/test_verify_raw_outputs.py` (14) + `tests/test_agent_run_log.py` (23). Test-Total: 139 → 176.
- **SKILL.md Step 0.3 erweitert** — Tabelle der Helper-Scripts um Verifier + Logger ergänzt.
- **Slash-Command Step 4 erweitert** — Pflicht-Gate dokumentiert.

### Hinzugefügt — Catalog-Parser und Report-Builder (Issue #11)

Inline-Heredocs sind jetzt vollständig durch dedizierte Helper-Scripts ersetzt. Im ersten realen Audit wurden Inline-Python-Blöcke ad hoc generiert, was auf Windows Git Bash mehrfach an Quoting gecrasht ist.

- **`tools/parse_catalog.py`** — parst alle Check-Frontmatter, validiert MANIFEST.txt-Konsistenz, listet Kategorien/Severities. CLI: `--format {json,table,manifest-check}`. Pflicht-Felder werden hart enforced (jede Inkonsistenz crasht laut, statt stille Defaults).
- **`tools/build_report.py`** — generiert `audit-report.md` aus `summary.json` + `findings/` + Profile. Sieben Pflicht-Sektionen, deterministisch reproduzierbar. Findings werden nach Severity sortiert; fehlende Finding-Docs werden im Report explizit als Validation-Lücke markiert.
- **Standalone-Bootstrap fix** — `aggregate_results.py` und `parse_catalog.py` setzen jetzt `sys.path` für Direktaufruf via `python tools/<x>.py`. Vorher funktionierten sie nur via pytest.
- **SKILL.md Step 0.3** — Inline-Heredocs sind jetzt explizit verboten; Tabelle aller Helper-Scripts mit Aufgabe/Aufruf.
- **Slash-Command `audit-mcp.md`** — Step 2 und Step 6 rufen Helper-Scripts statt Inline-Loops auf. `python`/`python3` zu allowed-tools hinzugefügt.
- **36 neue pytest cases** — `tests/test_parse_catalog.py` (16) + `tests/test_build_report.py` (20). Test-Total: 103 → 139.

### Hinzugefügt — Findings-Persistenz-Aggregator (Issues #8 und #9)

Im ersten Audit (`srgssr-mcp`, 2026-04-30) berichteten drei Stages drei verschiedene Zahlen für dieselben Daten — Step 5 sagte 15 Findings, Step 6 sagte 6, auf Disk waren 6. Strukturelle Lösung:

- **`tools/aggregate_results.py`** — Single-Source-of-Truth-Aggregator. Liest `verification-results.json`, produziert `summary.json` mit canonical Counts, validiert `findings/` gegen `expected_ids`. CLI: `aggregate`, `expected-findings`, `validate`.
- **Findings-Persistenz-Policies** — explizite Wahl zwischen `fail-or-partial` (Default), `fail-only`, `needs-attention`. Policy wird in `summary.json` persistiert.
- **Schema-Validierung** — `CheckResult` rejectet ungültige Status- und Severity-Werte beim Laden.
- **Validation-Gate** — `validate <audit_dir>` exitet mit Code 1 wenn `findings/*.md` nicht zu `expected_ids` passt. Pflicht-Schritt vor Audit-Abschluss.
- **`docs/verification-results-schema.md`** — formale Spec der Datenkontrakte zwischen Step 4/5/6.
- **`tests/test_aggregate_results.py`** (32 Cases) — inkl. Regression-Test, der den exakten srgssr-Bug reproduziert (nur 6 von 15 Findings persistiert) und vom Validator gefangen wird.
- **SKILL.md Step 5/6-Update** — verbindliche Spec, dass alle Counts aus `summary.json` zu lesen sind, nie neu zu berechnen.

### Hinzugefügt — Reproduzierbarkeits-Hardening (Issues #6, #7, #10)

Initiale Hardening-Welle nach dem srgssr-Audit-Lauf auf Windows/Git Bash:

- **Kanonischer `applies_when`-Evaluator** (`tools/eval_applicability.py`): hand-rolled recursive-descent parser, kein `eval()`. Strict-typed Vergleiche (string-vs-string, bool-vs-bool, list-vs-list-membership). Unbekannte Felder, Type-Mismatches und Parse-Errors werden laut, nicht stille `False`. Unterstützt CLI: `expr`, `catalog`. Funktioniert mit Bare-Profile, Wrapped-Profile, oder Portfolio-File.
- **DSL-Spezifikation** (`docs/applies-when-dsl.md`): formale Grammar, Operator-Präzedenz, Type-Rules, bekannte Anti-Patterns.
- **Pytest-Suite** (`tests/test_applicability.py`, 45 Cases): deckt alle DSL-Konstrukte, Error-Paths, und Real-World-Catalog-Regressionen ab.
- **Cross-Platform-Pfad-Helpers** (`tools/path_utils.py`, `tools/paths.sh`): konvertieren zwischen POSIX-Drive-Form (`/c/Users/foo`) und Windows-Form (`C:\Users\foo`). Lösen das Read-Tool-Path-Problem auf Windows.
- **UTF-8-Stdio-Force** (`force_utf8_stdio()` + `ensure_python_utf8`): vermeidet `cp1252`-Crashes bei Emojis/Umlauten.
- **CI-Workflow** (`.github/workflows/test.yml`): pytest auf Ubuntu + Windows, Python 3.11 + 3.13.
- **`.gitattributes`** mit `eol=lf` für `*.sh`/`*.py`/`*.yml`/`*.yaml`/`*.md`/`*.txt` — verhindert CRLF-Probleme auf Windows-Checkouts mit `autocrlf=true`.
- **CRLF-tolerante Frontmatter-Regex** als Defence-in-Depth, falls `.gitattributes` mal nicht greift.
- **SKILL.md-Update**: neuer Schritt 0 mit Cross-Platform-Voraussetzungen; Schritt 3 verweist auf canonical evaluator.

### Roadmap nach v1.0.0

Nicht-blockierende Features für künftige Releases:

- `reference/anti-patterns.md` mit wiederverwendbaren Code-Snippets aus wiederkehrenden Findings
- CI-Lint im Skill-Repo, der das Frontmatter aller Check-Files validiert (über `parse_catalog.py manifest-check` hinaus)
- Audit-Findings-Sub-DB unter dem Notion-Audit-Tracker
- Parallelism in `audit-portfolio.sh` via `xargs -P`
- Profile-Override-Layer (lokale Datei merged mit Tracker-Werten beim `pull`)
- `write_access` vs. `write_capable`-Schema-Migration (Issue #13)

---

## [v0.7.0] — 2026-04-30

### Hinzugefügt — Notion-Audit-Tracker-Integration (Muster 3, bidirektional)

Neuer Stdlib-Python-Client `audit-notion-sync.py` als Brücke zwischen Notion-Tracker (`a2736a65-677d-4cf3-9f94-e874f74a1975`) und dem v0.6.0-Portfolio-Workflow. Drei Subcommands:

- **`health`** — verifiziert `NOTION_TOKEN` + DB-Zugriff, listet Bot-Name, DB-Titel, Property-Count, warnt wenn die `Org-Kontext`-Spalte fehlt.
- **`pull`** — liest Tracker-Entries (default-Filter: `Audit-Status` ∈ {`Triagiert`, `In Audit`}; `--all` für alle) und schreibt eine vollständige `portfolio.yaml`. Refused-by-default Overwrite ohne `--force`. Behandelt Notion-Pagination automatisch.
- **`push`** — aktualisiert eine Tracker-Karte: setzt `Findings` (number), `Audit-Status` (select), appendet `Notizen` mit Report-Pfad/URL. `--dry-run` zeigt das Payload ohne PATCH-Call.

`audit-portfolio.sh` bekommt zwei neue Flags:
- `--from-notion` — `pull` läuft vorab und ersetzt `portfolio.yaml`.
- `--sync-back` — nach jedem erfolgreichen Audit-Run wird automatisch `push <server> --findings N --status "Findings dokumentiert" --report <path>` aufgerufen.

**Architektur-Entscheidungen:**
- **Stdlib-only** (`urllib.request`, `json`, `argparse`) — keine `pip install`-Dependencies. Funktioniert auf jedem Python-3.9+-System.
- **Token via `NOTION_TOKEN` env var, niemals committed** — `.env*` und `portfolio.yaml` sind gitignored.
- **DB-ID konfigurierbar via `NOTION_AUDIT_DB_ID`** mit Default auf den Schulamt-Tracker; die alte falsche ID `308e0a91…` aus `SKILL.md` wurde gefixt auf die korrekte `a2736a65…`.
- **Org-Kontext als `multi_select`-Spalte im Tracker:** Optionen `Stadt Zürich`, `Schulamt`, `Volksschule`, `Enterprise`. Der Pull-Script mappt diese 1:1 auf die context-Flags der `applies_when`-Expressions. Falls die Spalte fehlt, warnt `health` und context-Flags defaulten auf `false` (CH-Compliance-Checks greifen dann nicht).
- **Konservative Defaults für nicht-modellierte Tech-Flags** (`uses_sampling=false`, `uses_sequential_thinking=false`, `tools_include_filesystem=false`, `tools_make_external_requests=true`) — pro Server manuell in `portfolio.yaml` overridebar.
- **Custom YAML-Emitter** statt PyYAML-Dependency: dumpt den begrenzten Strukturraum (servers/profile/list/dict-of-scalars) deterministisch und yq-kompatibel.
- **Pull verhindert versehentliches Überschreiben** — `--force` notwendig, sobald `portfolio.yaml` existiert. Verhindert Daten-Verlust bei manuellen Profil-Edits.
- **Push referenziert Pages via Server-Name** statt Page-ID; Page-ID-Override via `--page-id` möglich. Bei mehrdeutigem Server-Name wird abgebrochen.
- **Formula-Felder** (`Risiko-Score`, `Reife-Score`, `Prio`) werden gelesen aber niemals geschrieben — sind in Notion read-only.

**Neue Files:**
- `audit-notion-sync.py` — Notion-Bridge (executable)

**Geänderte Files:**
- `audit-portfolio.sh` — `--from-notion`, `--sync-back` Flags + Helper-Funktion `require_notion_sync`
- `SKILL.md` — DB-ID-Fix `308e0a91…` → `a2736a65…`
- `README.md` — Notion-Sync-Abschnitt
- `CHANGELOG.md` — v0.7.0-Eintrag

**Setup:**
```bash
# 1. Notion: Audit-Tracker → ••• → Connections → Add → "Claude Code"
# 2. Multi-select-Property "Org-Kontext" anlegen mit Optionen:
#    Stadt Zürich, Schulamt, Volksschule, Enterprise
# 3. Lokal:
export NOTION_TOKEN="ntn_..."     # in shell-rc, nicht committen
python3 audit-notion-sync.py health
python3 audit-notion-sync.py pull
./audit-portfolio.sh              # liest portfolio.yaml; oder
./audit-portfolio.sh --from-notion --sync-back   # bidirektionaler Lauf
```

**Bekannte Einschränkungen:**
- Pull überschreibt manuelle `portfolio.yaml`-Edits (bis Override-Layer in v0.7.1 oder später kommt).
- `Audit-Status` ist `select` (nicht `status`-Type) — das match unsere Konvention, aber falls du den Tracker auf `status` umstellst, muss der Push-Code auf das `status`-API-Format angepasst werden.
- Sequenziell auch im Notion-Sync — paralleles Push würde Notion-Rate-Limits riskieren.

---

## [v0.6.0] — 2026-04-30

### Hinzugefügt — Portfolio-Batch-Audit (Muster 1: headless via `claude -p`)

Neues Top-Level-Script `audit-portfolio.sh` für sequenziellen Headless-Audit über mehrere MCP-Server hinweg. Pro Server: clone/pull → `claude -p` mit autoritativem Profil → Audit-Report einsammeln → in `portfolio-summary.md` aggregieren.

**Architektur-Entscheidungen:**
- **Sequenziell statt parallel** (vermeidet API-Rate-Limits beim ersten Run; Parallelism via `xargs -P` lässt sich später trivial nachrüsten)
- **Profil autoritativ aus `portfolio.yaml`** — der Headless-Marker im Prompt («Profil ist autoritativ») weist `/audit-mcp` an, Schritt 1 (Profil-Bestätigung) zu überspringen. Kleine Ergänzung in `.claude/commands/audit-mcp.md` dokumentiert diesen Modus.
- **`portfolio.yaml` ist `.gitignore`d**, nur `portfolio.example.yaml` als Template wird committet — verhindert versehentliches Pushen von Server-Listen / Deployment-Details.
- **yq-Variant-Detection:** Script erkennt zur Laufzeit ob Mike Farahs Go-yq oder kislyuks Python-yq installiert ist; passt YAML-Output-Flag entsprechend an. Bei Python-yq wird zusätzlich `jq` geprüft (Python-yq ist ein jq-Wrapper).
- **Skip-Logik standardmässig an:** wenn `<repo>/audits/<heute>-*` existiert, wird übersprungen. `--force` überschreibt.
- **Subset-Filtering** via positionalen Args: `./audit-portfolio.sh zh-education-mcp foo-mcp`.
- **Remote-URL-Validierung:** wenn ein lokaler Klon existiert, wird die `origin`-URL gegen `portfolio.yaml` geprüft — bei Abweichung Re-Clone, damit das Script keinen falschen Server unter altem Namen auditiert.
- **Aggregation in `portfolio-summary.md`:** Tabelle mit Server | Status | Findings-Counts (critical/high/medium/low) | Production-Ready | Report-Pfad. Severity-Extraktion liest das Tabellen-Format aus `templates/finding.md` (`| **Severity** | critical |`).

**Neue Files:**
- `audit-portfolio.sh` — Orchestrator (executable)
- `portfolio.example.yaml` — Template mit zwei Beispiel-Servern und allen Profil-Feldern

**Geänderte Files:**
- `.claude/commands/audit-mcp.md` — Headless-Modus-Hinweis in Schritt 1
- `.gitignore` — `portfolio.yaml` und `portfolio-logs/`
- `README.md` — Portfolio-Audit-Abschnitt
- `checks/MANIFEST.txt` — mitgewachsen auf 68 IDs (inkl. v0.5.0-Anhang-Coverage)

**Setup:**
```bash
cp portfolio.example.yaml portfolio.yaml
$EDITOR portfolio.yaml         # Server-Liste anpassen
./audit-portfolio.sh --dry-run # Plan verifizieren
./audit-portfolio.sh           # echter Run
```

**Bekannte Einschränkungen:**
- `claude -p` mit Slash-Commands inline ist abhängig von Claude-Code-Version; falls die Slash-Command-Erkennung im Headless-Mode nicht greift, kann der Prompt alternativ den `audit-mcp.md`-Inhalt direkt einbetten (Folge-Iteration).
- Sequenziell: bei 30 Servern × ~10 min/Audit = ~5 h Wallclock. Parallelism ist v0.6.1-Material.
- Profil-Inferenz (Schritt 1, Weg C) wird im Headless-Modus nicht genutzt — alle Profile müssen in `portfolio.yaml` explizit gesetzt sein.

---

## [v0.5.0] — 2026-04-26

### Hinzugefügt — Anhang-Coverage (Architektur-Disziplin + Security-Verstärkung + Operative Disziplin)

Lücken-Analyse gegen `mcp-server-architecture-best-practice.pdf` zeigte, dass v0.4.0 etwa 65–70% des Anhang-Inhalts vollständig deckte. v0.5.0 schliesst die identifizierten Lücken mit 14 neuen Checks in drei Clustern.

**Cluster 1 — Architektur-Disziplin (5 Checks):**
- `ARCH-008` — Drei MCP-Primitive nutzen (Tools, Resources, Prompts)
- `ARCH-009` — Tool Annotations explizit (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`)
- `ARCH-010` — **Idempotency-Keys + Compensating Actions** (CRITICAL bei Write-Servern, schliesst die SOLID-Idempotency-Lücke)
- `ARCH-011` — Standardisierte Repo-Struktur (Sormena-Pattern)
- `ARCH-012` — protocolVersion-Pinning + CHANGELOG + SDK-Update-Disziplin

**Cluster 2 — Security-Verstärkung (5 Checks):**
- `SEC-019` — **Lethal Trifecta vermeiden** (CRITICAL, Server-Separation Read vs Write/Send)
- `SEC-020` — **Command Injection Prevention** (CRITICAL, 43%-Lücke gemäss Equixly 2025)
- `SEC-021` — Egress-Allow-List auf Code- und Network-Layer
- `SEC-022` — Tool-Hash-Pinning + Namespace-Präfix gegen Rug Pull
- `SEC-023` — DLP-Scanning auf Tool-Outputs (ergänzt HITL-003 für Non-Sampling-Pfad)

**Cluster 3 — Operative Disziplin (4 Checks, neue Kategorie OPS):**
- `OBS-006` — OpenTelemetry Distributed Tracing pro Tool-Call
- `OPS-001` — Test-Strategie: Unit-Tests mocked + Live-Tests gemarkert
- `OPS-002` — Doku-Standard: bilingualer README, ASCII-Diagramm, Limits-Sektion
- `OPS-003` — Phasenarchitektur: Read-only First, dann Write, dann Multi-Agent

### Status

Check-Katalog: **68 Checks**, alle 8 Kategorien.

- `ARCH`: 12 / 12 ✅
- `SDK`: 5 / 5 ✅
- `SEC`: 23 / 23 ✅
- `SCALE`: 6 / 6 ✅
- `OBS`: 6 / 6 ✅
- `HITL`: 5 / 5 ✅
- `CH`: 8 / 8 ✅
- `OPS`: 3 / 3 ✅ (neue Kategorie)

**Severity-Verteilung:**
- critical: 15 (22%)
- high: 31 (46%)
- medium: 22 (32%)

### Gap-Coverage gegen Anhang

Vollständige Abdeckung der drei Anhang-Sektionen:
- A (Architektur): A1, A2, A3, A4, A5, A6, A7, A8, A9 — alle abgedeckt
- B (Sicherheit): B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11, B12 — alle abgedeckt
- C (Operative Praxis): C1, C2, C3, C4 — alle abgedeckt

Plus die SOLID-Eselsbrücke ist nun komplett: **S**andbox (SEC-007), **O**Auth (SEC-001/2/3), **L**east Privilege (SEC-003), **I**dempotency (ARCH-010), **D**efense-in-Depth (über alle Layer).

---

## [v0.4.0] — 2026-04-26

### Hinzugefügt — Claude-Code-Slash-Command-Integration

Der Audit-Workflow ist nun als Claude-Code-Slash-Command `/audit-mcp <repo>` ausführbar. Standard-Automatisierungstiefe: alle `automated`/`config_check`/`documentation_check`-Modi laufen automatisch, `code_review`/`runtime_test`-Modi werden als TODOs mit Such-Pattern in den Report geschrieben.

> **Erratum (nachträglich, 2026-04-29):** Im ursprünglichen v0.4.0-Eintrag wurde die Anzahl Checks fälschlich mit 53 angegeben — tatsächlicher Stand zum Release-Zeitpunkt war 54. Die Diskrepanz entstand durch einen Off-by-one-Zählfehler beim Übergang von v0.3.0 zu v0.4.0. v0.5.0 baut korrekt auf 54 + 14 = 68 Checks auf.

**Neue Files:**
- `.claude/commands/audit-mcp.md` — Slash-Command-Definition (orchestriert die 6 Schritte aus `SKILL.md`)
- `setup-slash-command.sh` — installiert den Symlink nach `~/.claude/commands/audit-mcp.md` für globale Verfügbarkeit

**Architektur-Entscheidungen:**
- File wohnt im Skill-Repo (versioniert mit Skill-Updates), wird via Symlink user-global verfügbar gemacht
- `allowed-tools` strikt limitiert auf `Bash(grep|find|curl|git|ls|cat|...)`, `Read`, `Write`, `Glob` — keine Tool-Surface jenseits der Audit-Operationen
- Profil-Load mit drei Fallback-Wegen: User-Conversation → Notion-Card-Copy-Paste → Repo-Inferenz (mit konservativen Defaults)
- Bei mehr als zwei geratenen Profil-Werten bricht der Command ab und fragt — falsches Profil = falscher Audit
- Nutzt ausschliesslich Bash-Snippets aus den Check-Files, kein erfundenes Pattern-Match
- Output-Verzeichnis pro Audit: `<repo>/audits/YYYY-MM-DD-<server-name>/` mit `audit-report.md`, `findings/`, `raw/`
- Bei wiederholtem Audit am gleichen Tag: `-vN`-Suffix statt Überschreiben

**Setup:**
```bash
git clone https://github.com/malkreide/mcp-audit-skill.git
cd mcp-audit-skill
./setup-slash-command.sh
```

Danach in jeder Claude-Code-Session: `/audit-mcp <repo-url-or-path>`.

---

## [v0.3.0] — 2026-04-26

### Hinzugefügt — SEC Edge-Cases (Final)

Elf SEC-Checks komplettieren die Security-Kategorie. Geordnet nach Portfolio-Relevanz für das Schulamt-Portfolio (Universal → Lokal → File → DNS → OAuth → Multi-Server).

**Cluster 1 — Universal (alle Server):**
- `SEC-018` — Input-Validation an Tool-Boundaries (Pydantic strict / Zod)
- `SEC-013` — API-Key-Storage: Secret Manager statt Plain-Text Env-Vars

**Cluster 2 — Lokale stdio-Server:**
- `SEC-006` — stdio-Transport zwingend für lokale Server (Netzwerk-Isolation)
- `SEC-007` — Container-Sandboxing mit minimalen Privilegien
- `SEC-008` — Pre-Configuration Consent für Local-Server-Installation

**Cluster 3 — File-Tools:**
- `SEC-017` — Path-Traversal-Prevention (Allow-List + safe_resolve)

**Cluster 4 — DNS:**
- `SEC-005` — DNS-Rebinding-Prevention via DNS-Pinning (TOCTOU-Schutz)

**Cluster 5 — OAuth-Proxy:**
- `SEC-003` — Progressive Scope-Minimierung mit WWW-Authenticate-Challenges
- `SEC-011` — Cookie-Security: __Host-Prefix, Secure, HttpOnly, SameSite
- `SEC-012` — Clickjacking-Protection: X-Frame-Options + CSP frame-ancestors

**Cluster 6 — Multi-Server-Cluster:**
- `SEC-014` — Tool-Allow-Listing via MCP-Gateway-Pattern
- `SEC-015` — Pre-Flight Tool-Poisoning Detection

### Status

Check-Katalog: **53 von ~50 Checks** vollständig (Plan war ~50, finale Zählung +3 durch granularere Aufteilung mancher PDF-Themen). Alle sieben Kategorien komplett.

- `ARCH`: 7 / 7 ✅
- `SDK`: 5 / 5 ✅
- `SEC`: **18 / 18 ✅**
- `SCALE`: 6 / 6 ✅
- `OBS`: 5 / 5 ✅
- `HITL`: 5 / 5 ✅
- `CH`: 8 / 8 ✅

### v0.3 markiert das vollständige Skill

Der Check-Katalog ist nun produktiv einsatzbereit für alle Server-Profile im Schulamt-Portfolio. Künftige Erweiterungen kommen aus zwei Quellen:
1. Real-World-Findings beim Audit der 29 Server, die neue Pattern aufzeigen
2. PDF-Updates mit neuen Best Practices (z.B. neue Specs der MCP-Steering-Group)

---

## [v0.2.4] — 2026-04-26

### Hinzugefügt — HITL & Schweiz-Compliance Wave (Final)

Vier HITL-Checks und sieben CH-Checks. Komplettiert die Kategorien `HITL` und `CH`. Damit ist der Check-Katalog operativ einsatzbereit für das Schulamt-Portfolio.

**Human-in-the-Loop (4):**
- `HITL-001` — Sampling Request Review: User-UI vor LLM-Send
- `HITL-002` — Sampling Response Review: Output-Validation vor Server-Übergabe
- `HITL-003` — **Data Redaction**: PII-Filter vor LLM-Send (CRITICAL bei nicht-public + Sampling)
- `HITL-004` — Sequential Thinking Object-Sanitization gegen Key-Leaks

**Schweiz-Compliance (7):**
- `CH-002` — **DSG-konforme Personendaten-Verarbeitung** mit Rechtsgrundlage (CRITICAL bei PII)
- `CH-003` — Lehrpersonen-Einwilligung bei Volksschule-Daten (Auskunfts-/Berichtigungsrecht)
- `CH-004` — OGD-CH Lizenz-Compliance: CC BY 4.0 Attribution
- `CH-005` — ISDS Stadt Zürich Schutzbedarfsklasse-Mapping (3 Schutzziele)
- `CH-006` — Schulamt Klassifikationsschema (BUI/VERT/SVERT, Aggregations-Risiko)
- `CH-007` — Datenresidenz Backup-Region (Backups als gleichwertige Verarbeitung)
- `CH-008` — **EDÖB-Meldepflicht** bei Datenschutz-Verletzungen (CRITICAL, 72h-Frist)

### Status

Check-Katalog: **42 von ~50 Checks** vollständig. Alle sieben Kategorien mit operativ einsetzbarem Check-Set abgedeckt.

- `ARCH`: 7 / ~7 ✅ vollständig
- `SDK`: 5 / ~5 ✅ vollständig
- `SEC`: 6 / ~18 (kritische Subset komplett, Rest in Roadmap für v0.3)
- `SCALE`: 6 / ~6 ✅ vollständig
- `OBS`: 5 / ~5 ✅ vollständig
- `HITL`: 5 / ~5 ✅ vollständig
- `CH`: 8 / ~8 ✅ vollständig

### Verbleibend für v0.3

Nicht-kritische SEC-Checks (~11): SEC-003 (Scope-Minimierung), SEC-005 (DNS-Pinning), SEC-006/007/008 (Local-Server / Container-Sandbox / Pre-Config-Consent), SEC-011/012 (Cookie-Security / Clickjacking), SEC-013 (API-Key-Storage), SEC-014/015 (Tool-Allow-Listing / Tool-Poisoning), SEC-017 (Path-Traversal), SEC-018 (Input-Validation).

Diese Checks decken Edge-Cases ab, die im Schulamt-Portfolio aktuell noch nicht produktionsrelevant sind. Werden ergänzt, sobald Server in Production gehen, die OAuth-Proxy nutzen oder File-Tools exponieren.

---

## [v0.2.3] — 2026-04-26

### Hinzugefügt — Skalierung & Observability Wave

Fünf SCALE-Checks und vier OBS-Checks. Komplettiert die Kategorien `SCALE` und `OBS` aus dem PDF.

**Skalierung (5):**
- `SCALE-001` — Streamable HTTP statt stdio für Cloud-Deployments
- `SCALE-003` — Mcp-Session-Id Routing via Edge-LB (HAProxy Stick-Tables / NGINX Hash)
- `SCALE-004` — Containerization mit Multi-Stage-Builds (Image-Grösse + Non-Root-User)
- `SCALE-005` — MCP-Gateway für Enterprise (Anti-Shadow-MCP)
- `SCALE-006` — Resource-Limits per Container (Memory, CPU, FDs)

**Observability (4):**
- `OBS-002` — Mask Error Details (keine Stacktraces / SQL ans LLM)
- `OBS-003` — Structured Logging mit RFC 5424 Severity-Stufen
- `OBS-004` — **stderr für stdio-Server** (CRITICAL — stdout reserviert für Protocol)
- `OBS-005` — SIEM-Integration für Audit-Logs (Datadog EU / Splunk)

### Status

Check-Katalog: 31 von ~50 Checks vollständig. Verbleibend: ~10 Checks in v0.2.4 (HITL + CH).
- `ARCH`: 7 / ~7 ✅ vollständig
- `SDK`: 5 / ~5 ✅ vollständig
- `SEC`: 7 / ~18 (kritische Subset komplett)
- `SCALE`: 6 / ~6 ✅ vollständig
- `OBS`: 5 / ~5 ✅ vollständig
- `HITL`: 1 / ~4
- `CH`: 1 / ~7

---

## [v0.2.2] — 2026-04-26

### Hinzugefügt — Architektur & SDK Wave

Fünf Architektur-Checks und vier SDK-Checks. Komplettiert die Kategorien `ARCH` und `SDK` aus dem PDF.

**Architektur (5):**
- `ARCH-002` — Tool-Beschreibung mit Use-Case-Tags (`<use_case>`, `<important_notes>`)
- `ARCH-003` — «Not Found» Anti-Pattern: Fuzzy-Match + Suggestions statt leerer Antworten
- `ARCH-004` — Inversion of Control: Transport-agnostische Server-Logik (stdio + SSE identisch)
- `ARCH-006` — Tool-Budget: High-Level-Use-Cases statt API-Mapping 1:1
- `ARCH-007` — Capability-Aggregation: Composability intern, Atomarität extern

**SDK (4):**
- `SDK-001` — FastMCP Lifespan via `@asynccontextmanager` + AsyncExitStack
- `SDK-002` — Pydantic v2 / TypedDict / Dataclass als Tool-Returns
- `SDK-003` — Context Injection für Progress-Reports und Logging
- `SDK-004` — CORS `Mcp-Session-Id` Exposure bei HTTP/SSE-Deployments

### Status

Check-Katalog: 22 von ~50 Checks vollständig. Verbleibend: ~28 Checks in v0.2.3 + v0.2.4.
- `ARCH`: 7 / ~7 ✅ vollständig
- `SDK`: 5 / ~5 ✅ vollständig
- `SEC`: 7 / ~18 (kritische Subset komplett)
- `SCALE`: 1 / ~6
- `OBS`: 1 / ~5
- `HITL`: 1 / ~4
- `CH`: 1 / ~7

---

## [v0.2.1] — 2026-04-26

### Hinzugefügt — Critical Security Wave

Sechs kritische Security-Checks aus dem PDF-Anhang. Alle haben Severity `critical` und müssen vor Production-Release bestanden sein.

- `SEC-002` — Token Passthrough Prohibition (RFC 8707 Audience Validation)
- `SEC-004` — SSRF-Prevention: HTTPS-Enforcement + IP-Blocklisting (mit DNS-Rebinding-Schutz)
- `SEC-009` — Session-ID Cryptographic Binding an validierte user_id
- `SEC-010` — OAuth State Parameter: Single-Use, max 10min TTL (Redis GETDEL)
- `SEC-016` — 0.0.0.0-Binding-Prevention (NeighborJack-Schutz)
- `ARCH-005` — Keine Hardcoded Secrets (Pydantic SecretStr + Gitleaks/Trufflehog CI)

### Status

Check-Katalog: 13 von ~50 Checks vollständig (v0.1.0: 7 Sample + v0.2.1: 6 Critical). Verbleibend: ~37 Checks in v0.2.2 bis v0.2.4.

---

## [v0.1.0] — 2026-04-26

### Hinzugefügt — Initial Release

**Skill-Methodik:**
- `SKILL.md` mit 6-Schritte-Audit-Verfahren
- Profil-getriebene Applicability-Logik
- Severity-Disziplin: critical / high / medium / low
- Sieben Check-Kategorien: ARCH, SDK, SEC, SCALE, OBS, HITL, CH

**Templates:**
- `templates/finding.md` — Finding-Dokumentation
- `templates/audit-report.md` — Server-Gesamtreport

**Reference:**
- `reference/best-practices-summary.md` — komprimiertes PDF

**Sample-Checks (7 von ~50 geplant):**
- `ARCH-001` — Tool Naming Convention (medium, universal)
- `SDK-005` — TypeScript Strict Mode + Zod (high, TypeScript-only)
- `SEC-001` — Confused Deputy: Per-Client Consent Flow (critical, OAuth-Proxy)
- `SCALE-002` — Stateful Load Balancing für Streamable HTTP/SSE (high, HTTP/SSE)
- `OBS-001` — Protocol vs. Execution Errors (high, universal)
- `HITL-005` — Destructive Operation Confirmation (critical, write-capable)
- `CH-001` — DSG/EDÖB Datenresidenz Schweiz/EU (high, non-public-data)

### Bekannt unvollständig

Der Check-Katalog enthält in v0.1 nur 7 Sample-Checks zur Format-Validierung. Die verbleibenden ~43 Checks sind in `docs/roadmap.md` dokumentiert und werden in v0.2 ergänzt:

- ARCH: 6 weitere Checks (Inversion of Control, Tool-Beschreibungen, Tool-Budget, etc.)
- SDK: 4 weitere Checks (Lifespan-Management, Pydantic-Returns, Context-Injection, CORS)
- SEC: 17 weitere Checks (Token Passthrough, SSRF, Session-Hijacking, etc.)
- SCALE: 5 weitere Checks (Streamable HTTP, Container, MCP-Gateway, etc.)
- OBS: 4 weitere Checks (Mask-Error-Details, Structured Logging, SIEM, etc.)
- HITL: 4 weitere Checks (Sampling-Review, Data-Redaction, Sequential Thinking, etc.)
- CH: 7 weitere Checks (Personendaten-Verarbeitung, OGD-Lizenz, ISDS, etc.)

---

## Versions-Historie

Das Repository wurde mit **v0.5.0** publiziert. Frühere Versionen (v0.1.0 bis
v0.4.0) sind in diesem CHANGELOG dokumentiert, existieren aber nicht als
separate Git-Tags — sie repräsentieren Iterationsstände während der
initialen Skill-Entwicklung vor dem GitHub-Push.

[Unreleased]: https://github.com/malkreide/mcp-audit-skill/compare/v3.4.0...HEAD
[v3.4.0]: https://github.com/malkreide/mcp-audit-skill/releases/tag/v3.4.0
[v3.3.0]: https://github.com/malkreide/mcp-audit-skill/releases/tag/v3.3.0
[v3.2.0]: https://github.com/malkreide/mcp-audit-skill/releases/tag/v3.2.0
[v3.1.0]: https://github.com/malkreide/mcp-audit-skill/releases/tag/v3.1.0
[v3.0.0]: https://github.com/malkreide/mcp-audit-skill/releases/tag/v3.0.0
[v2.0.0]: https://github.com/malkreide/mcp-audit-skill/releases/tag/v2.0.0
[v0.5.0]: https://github.com/malkreide/mcp-audit-skill/releases/tag/v0.5.0
