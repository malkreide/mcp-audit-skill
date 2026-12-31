# Re-Audit-Warteschlange

**Stand:** 2026-12-10 · **Letztes geprüftes Release:** `v3.4.0`; dazu `[Unreleased]` (feuert — `OBS-001`, Fall c) · **Jüngste offene Auslöser:** `[Unreleased]` `OBS-001`, `v2.1.0`, dazu **§5e für 39 Server** (releaseunabhängig, siehe Nachtrag) · **Regel:** [`SKILL.md` §5](../SKILL.md#versionierung-des-check-katalogs)

---

## `[Unreleased]` — 2026-12-10 — `OBS-001`, das Flag statt des Texts

### Was gefeuert hat

| Änderung | §5-Prüfung | Ergebnis |
|---|---|---|
| `OBS-001` Pass-Pattern: `raise ToolError` statt eines zurückgegebenen Dicts mit `isError` | Fall **c)** bei einem `high`-Check, `enforced`: Das alte Pattern lehrte eine Form, die das Flag nicht setzt. Ein `pass` danach belegt nichts | **feuert** |
| `OBS-001` Modus 3 Pflicht, zwei Messungen über einen echten Client | Fall **c)**: Ein `pass` nur aus Modus 1 war blind für das Flag | **feuert** (derselbe Auslöser) |
| `OBS-001` Fail-Pattern: ungefangene Ausnahme kommt mit Flag an | Das alte Fail-Pattern konnte ein `fail` vergeben, wo heute keines entsteht. Gegenrichtung, macht höchstens ein altes Finding gegenstandslos | **feuert nicht** |
| `ARCH-014`: 5-s-Frist von `mcpfs` als Prosa | Kein Kriterium geändert | **feuert nicht** |
| `tools/probe_error_flag.py`, SKILL.md §2.8 | Werkzeug und Doku, kein Check | **feuert nicht** |
| `ARCH-022`: Doppelmessung durch Kantensuche und Vertauschprobe ersetzt, Kriterien enger | Inhaltlich Fall **c)**: Ein `pass` aus der Doppelmessung belegt nichts. §5 gilt aber nur für `critical` und `high`, `ARCH-022` ist `medium` und `advisory` | **feuert nicht** |
| `OBS-008`: offene Eingabe statt `</dev/null`, Schattenpaket als negative Kontrolle, `message` als Feldname | Gegenrichtung zu c): Das alte Verfahren meldete zu viel, nicht zu wenig. `medium`, `advisory` | **feuert nicht** |

### Wen es trifft

`OBS-001` gilt `always`. Betroffen ist also **jeder Server, dessen letztes
Audit `OBS-001` mit `pass` führt**, wenn dieses `pass` nicht aus einem Lauf
über einen Client stammt. Welche Audits das sind, ist **nicht erhoben**: Die
Findings liegen in den Server-Repos, nicht hier.

Gemessen ist dagegen, wer heute am Flag scheitert. Der Lauf vom 2026-12-10
startete die 42 aktiven Server aus PyPI und provozierte je einen Fehler. Acht
meldeten ihn mit `isError: false`. Sie gehen zuerst:

| Server | Fix | neueste Version auf PyPI (Upload) |
|---|---|---|
| `amtsblatt-mcp` | PR #105, gemergt 2026-12-10 | 0.23.0 (2026-09-27) |
| `eth-library-mcp` | schon auf `main` (0.4.1) | 0.4.0 (2026-09-19) |
| `news-monitor-mcp` | PR #98, gemergt 2026-12-10 | 0.4.0 (2026-09-27) |
| `register-mcp` | PR #129, gemergt 2026-12-10 | 0.7.0 (2026-09-27) |
| `srgssr-mcp` | PR #140, gemergt 2026-12-10 | 2.1.0 (2026-09-20) |
| `swiss-culture-mcp` | PR #88, gemergt 2026-12-10 | 1.2.0 (2026-09-19) |
| `swiss-statistics-mcp` | PR #84, gemergt 2026-12-10 | 0.9.0 (2026-11-13) |
| `swiss-transport-mcp` | PR #83, gemergt 2026-12-10 | 0.5.0 (2026-09-26) |

Bei allen acht liegt der letzte Upload vor dem Fix: Kein veröffentlichtes
Paket trägt ihn. Modus 3 misst das veröffentlichte Paket. Ein gemergter Fix besteht erst nach
dem Release.

### Herkunft der Zahlen

42 Server und die acht Namen: Portfolio-Lauf vom 2026-12-10 über einen
`ClientSession` gegen die PyPI-Pakete, je ein provozierter Upstream-Fehler.
PR-Stände: GitHub-API, PyPI-Stände: `pypi.org/pypi/<dist>/json`, beide am selben Tag abgefragt. Nicht erhoben: die normale
Latenz, der `mcpfs`-Mount selbst, und für die übrigen 34 Server, ob jeder
provozierte Fehler ein Upstream-Fehler war oder ein Validierungsfehler.

---

## `v3.4.0` — 2026-11-29 — Katalog nach dem cp1252-Pilot

### Was gefeuert hat

**Nichts.** Je Änderung:

| Änderung | §5-Prüfung | Ergebnis |
|---|---|---|
| `OPS-005` Modus 1: Pipes ohne `pipefail` werden in den Befehlszeilen gesucht, nicht in `run: \|` | Formal Fall **c)** bei einem `high`-Check: Die alte Suche fand im Portfolio keine einzige Pipe, ein «kein Befund» zum Kriterium `pipefail` war also nicht gesucht. `adoption: advisory` blockiert aber nicht, kein `production_ready: true` stützte sich darauf | **feuert nicht** |
| `OPS-005` Modus 5: Testvorlage nach dem Piloten, liest `.claude/hooks/*.sh`; die Schleife liest dieselben Quellen | Fall **c)** im Kleinen: Ein Gate, das nur ein Hook aufruft, blieb unerwähnt. `advisory`, also wie oben | **feuert nicht** |
| `OPS-005`: Hinweis zu `PYTHONIOENCODING`, `amtsblatt-mcp` nicht mehr offen | Prosa, kein Kriterium | **feuert nicht** |
| `OPS-005`: zwei neue Pass-Kriterien, ungeprüfte Skripte beim Namen im Bericht und kein `python3` für Skripte des Repos in Hooks | Ein strengeres Kriterium ist kein Fall a) bis e): Es korrigiert kein früheres «bestanden», es verlangt mehr. Bei `advisory` blockiert es ausserdem nicht | **feuert nicht** |
| `OPS-005`: Pfadtrenner-Nachweis ausgeführt | Beleg zu einer bestehenden Aussage | **feuert nicht** |
| Werkzeuge dieses Repos: Installationsrat mit Zielumgebung (`install_hint`) | Keine Katalog-Änderung, nur Werkzeugausgabe | **feuert nicht** |
| README: `PYTHONUTF8=1` nur pro Sitzung | Keine Katalog-Änderung. Ein Audit, das unter einer dauerhaft gesetzten Variable lief, hat seine Gates trotzdem unter cp1252 gemessen, weil Modus 5 `PYTHONUTF8=0` setzt | **feuert nicht** |
| `scripts/build-skill.sh` gestrichen | Keine Katalog-Änderung, nur der Bauweg dieses Repos | **feuert nicht** |
| `tools/sweeps/fid006_sweep.py`: Ausgabe unter cp1252 | Keine Katalog-Änderung. Die Zahlen früherer Läufe bleiben gültig: Ein Lauf, der abbrach, lieferte keine Zahl, und ein Lauf, der durchlief, hatte keinen solchen Fund | **feuert nicht** |
| `OPS-006`: Pass-Kriterium nennt `.venv\Scripts\python.exe`, der Rat nennt seine Voraussetzungen (`uv`, Wurzelverzeichnis, pip in der venv) | Kein Fall a) bis e): Ein Rat mit `.venv\Scripts\python.exe` galt schon vorher als «nennt die Zielumgebung», nur stand er nicht in der Liste. `advisory` | **feuert nicht** |
| `IDENT-003` Modus 2: das Muster findet `jq --arg`, also den Versions-Sync in 41 Repos | Inhaltlich Fall **c)**: Ein «Inventar vollständig» war ohne diesen Schritt nicht gesucht. §5 gilt aber nur für `critical` und `high`, `IDENT-003` ist `medium` | **feuert nicht** |
| `OPS-005` Modus 5: `python3`-Suche mit `git grep`, endet nicht mehr mit 2 an einer fehlenden Datei | Die alte Suche lieferte nur einen unlesbaren Exit-Code, die Trefferzeilen standen trotzdem in der Ausgabe; kein «bestanden» stützte sich auf den Code. `advisory` | **feuert nicht** |
| `IDENT-003` Modus 1 ohne Heredoc, Modus 3 mit `.packages[]` statt `.packages[0]` | Beispielcode, kein Kriterium; das Kriterium «jeder `packages[*]`» stand schon da. `medium` | **feuert nicht** |

---

## `v3.3.0` — 2026-11-24 — `OPS-005`, Testvorlage und Schleife aus Modus 5

### Was gefeuert hat

**Nichts.**

| Änderung | §5-Prüfung | Ergebnis |
|---|---|---|
| Pass-Pattern: Ausnahmeliste `NICHT_GEFAHREN` mit Grund, Prüfung auf fehlende Datei | Formal Fall **c)** bei einem `high`-Check: Das alte Pattern meldete ein Gate, das es nicht gibt, als bestanden. `adoption: advisory` blockiert aber nicht, also stützte sich kein `production_ready: true` darauf | **feuert nicht** |
| Pass-Kriterium: Ein Gate, das der Test nicht fahren kann, steht als Ausnahme mit Grund | Das Kriterium wird erfüllbar, nicht strenger | **feuert nicht** |
| Bash-Schleife aus Modus 5: fährt nur noch von Hand eingetragene Gates, meldet den Rest als `UNGEPRUEFT` und eine fehlende Datei als `FEHLT` | Formal ebenfalls Fall **c)**: Auch die alte Schleife meldete ein fehlendes Gate nicht. `advisory`, also wie oben | **feuert nicht** |
| `severity`, `applies_when`, `adoption`, `spec_baseline` | unverändert (a, b, d, e) | **feuert nicht** |

### Warum die Schleife geändert ist

Sie führte im geprüften Repo jedes Skript aus, das ein Workflow oder pre-commit **erwähnt**, auch in einem Kommentar. In vier Repos gehört `record_fixtures.py` dazu, das ins Netz geht und Fixtures überschreibt. Ihre Fehlerausgabe legte sie als `err.txt` ins geprüfte Repo.

Die neue Schleife, gemessen an Kopien aller 45 Repos: 40-mal `BEFUND` (alle `check_version_sync.py`, dieselbe Zahl wie der Sweep), keine veränderte Datei. `FEHLT` meldet sie siebenmal, viermal `check_ruff_pin.py` und dreimal `check_version_sync.py`, weil die Liste im Block für das ganze Portfolio gleich war. Je Repo wird sie von Hand gesetzt. Gegen die alte Schleife sind drei der sieben Tests in `tests/test_ops_005_mode5_loop.py` rot.

### Warum die Vorlage geändert ist

Der Rollout-Plan im Abschnitt darunter hatte ihren zweiten Test als Hindernis genannt. Gemessen an Kopien aller 45 Repos:

| | alte Vorlage | neue Vorlage |
|---|---:|---:|
| zweiter Test rot, obwohl alles eingeordnet wäre | 45 | 0 |
| erster Test rot, solange der Pfeil steht | 40 | 40 |
| erster Test rot, nachdem er ersetzt ist | 0 | 0 |
| fehlendes Gate als bestanden gemeldet (`swiss-environment-mcp`, `check_ruff_pin.py`) | ja | nein |

---

## cp1252-Sweep zu `OPS-005`, Modus 5 — in 42 von 45 Repos bricht ein Gate (2026-11-22)

Der Abschnitt zu `v3.2.0` darunter liess offen, welche Repos betroffen sind. Erhoben hat es [`tools/sweeps/cp1252_sweep.py`](../tools/sweeps/cp1252_sweep.py) über 45 flache Klone. Der Sweep liefert eine Leseliste. Jeder der 236 Kandidaten ist von Hand nachgelesen, und die Einstufung unten ist die nach dem Nachlesen.

**§5 feuert nicht.** Am Katalog hat sich nichts geändert, und `OPS-005` ist `advisory`. Die Zahl ist aber die, die bei einer Promotion auf `enforced` (§5d) zu erheben wäre: Sie stünde heute bei 42 Repos.

### Was gemessen wurde

| | Zahl |
|---|---:|
| Repos gesamt | 45 |
| Python-Skripte unter `scripts/` | 230 |
| davon Gate (von Workflow oder pre-commit aufgerufen) | 164 |
| Zeichenketten mit Zeichen ausserhalb von cp1252 | 246 |
| davon Docstring / Eingabedatum / Kandidat | 7 / 3 / 236 |
| Repos mit mindestens einem Kandidaten | 43 |
| Repos mit bestätigtem Abbruch nach dem Nachlesen | **42** |
| davon durch den Lauf bestätigt (`UnicodeEncodeError`, Exit 1) | **40** |

Ohne Kandidaten sind `swiss-cultural-heritage-mcp` und `swiss-snb-mcp`, beide mit `tests/test_gates_cp1252.py`. `swiss-public-data-mcp` hat 23 Kandidaten und keinen Abbruch: Alle landen in Dateien, die mit `encoding="utf-8"` geschrieben werden. Die zwei Repos mit Abbruch ohne Lauf sind `discover-swiss-mcp` und `personakit-mcp`. Dort sind es `validate_repo.py` und `check_release_artifacts.py`, und die fährt der Sweep absichtlich nicht.

**Das Nachlesen bestätigt 163 der 236 Kandidaten, stuft 20 zurück und verwirft 53:**

| Einstufung | Zeichenketten | Bedeutung |
|---|---:|---|
| Abbruch | 163 | Der Text geht auf mindestens einem Pfad nach stdout. Bei `check_version_sync.py` steht er zusätzlich gemessen in der heutigen Ausgabe. Bei den nicht gefahrenen Skripten ist nicht erhoben, ob der Pfad heute erreicht wird |
| Abbruch möglich | 20 | Nur `check_version_sync.py`: Der Text geht nach stdout, steht aber beim heutigen Stand des Repos nicht in der Ausgabe (kein Badge im README, mehr als ein ruff-Pin) |
| Datei, UTF-8 | 26 | geschrieben wird eine Datei mit ausdrücklicher Kodierung |
| Eingabedatum | 19 | Bestandteile eines Regex (Emoji-Bereiche) und Vergleiche mit dem BOM U+FEFF |
| nur stderr | 8 | Python schreibt stderr immer mit `backslashreplace`; der Text wird hässlich, das Skript bricht nicht ab |

Die 163 verteilen sich auf 149 Zeichenketten in 46 Gates (40-mal `check_version_sync.py`, 4-mal `check_release_artifacts.py`, 2-mal `validate_repo.py`) und 14 in vier Skripten, die niemand automatisch aufruft.

**Ein Fund liegt ausserhalb der Kandidaten.** `meteoswiss-mcp`, `ingest_climate_normals.py`, Zeile 2 ist ein Docstring mit U+2192. Er wird über `description=__doc__` von `--help` gedruckt und bricht dort. Das Skript ist kein Gate. Die sechs übrigen Docstrings liest niemand aus.

**Kein betroffenes Gate hängt an pre-commit.** Von den fünf Hook-Aufrufen eigener Skripte im Portfolio trifft keiner ein Skript mit Abbruch. Betroffen sind damit Läufe unter Windows mit umgeleiteter Ausgabe (Agent, Pipe, Protokolldatei). Die Linux-CI bleibt überall grün.

### Was der Lauf sagt und was nicht

Gefahren wurden `check_version_sync.py` (42 Repos) und `check_ruff_pin.py` (41 Repos) unter `PYTHONIOENCODING=cp1252`, `PYTHONUTF8=0` und `PYTHONDONTWRITEBYTECODE=1`, mit Python 3.13.18.

| Gate | Läufe | `UnicodeEncodeError` | Exit 0 |
|---|---:|---:|---:|
| `check_version_sync.py` | 42 | 40 | 2 |
| `check_ruff_pin.py` unter ruff 0.16.9 | 41 | 0 | 30 |

**Ein Lauf ohne `UnicodeEncodeError` entlastet nicht.** Ein Gate, das vorher aus anderem Grund abbricht, erreicht die Zeile nicht. Elf `check_ruff_pin.py` enden unter 0.16.9 rot, weil ihr Repo eine andere Version pinnt. Deshalb lief der Sweep noch einmal mit 0.17.3 (10 grün) und mit 0.17.0 (1 grün). Jedes der 41 hat damit einmal seinen grünen Pfad erreicht, ohne `UnicodeEncodeError`. Ihr roter Pfad schreibt nach stderr. Kandidaten hat die Datei in keinem Repo.

### Funde je Repo

Zeichen stehen als Codepunkt. «Gate» heisst: von einem Workflow oder von pre-commit aufgerufen.

| Repo | Datei | Gate | Zeilen | Zeichen | Einstufung | Lauf unter cp1252 |
|---|---|---|---|---|---|---|
| `amtsblatt-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `amtsblatt-mcp` | `measure_coverage_matrix.py` | nein | 236 | U+26A0, U+FE0F | Abbruch | nicht gefahren |
| `bag-epl-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `bag-health-mcp` | `check_version_sync.py` | ja | 137, 139 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `bag-health-mcp` | `check_version_sync.py` | ja | 143 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `bakom-mcp` | `check_version_sync.py` | ja | 145, 147, 151 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `bakom-mcp` | `check_version_sync.py` | ja | 222, 239, 251 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `bakom-mcp` | `check_version_sync.py` | ja | 224 | U+2192 | nur stderr | Abbruch an anderer Zeile |
| `discover-swiss-mcp` | `check_release_artifacts.py` | ja | 68, 86, 122, 126, 138, 146, 148 | U+2192, U+2260, U+2713, U+2717 | Abbruch | nicht gefahren |
| `discover-swiss-mcp` | `p2_anchor_run.py` | nein | 83, 105, 114, 122 | U+2264, U+2265 | Abbruch | nicht gefahren |
| `discover-swiss-mcp` | `validate_repo.py` | ja | 123, 129, 138, 139, 140, 141 | U+200D … U+1FAFF (52 verschiedene) | Eingabedatum | nicht gefahren |
| `discover-swiss-mcp` | `validate_repo.py` | ja | 291, 354, 369, 401, 592, 661 | U+2192, U+2260, U+2717 | Abbruch | nicht gefahren |
| `eth-library-mcp` | `check_version_sync.py` | ja | 166, 168, 172 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `fedlex-mcp` | `check_version_sync.py` | ja | 158, 160, 165 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `global-education-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `hn-tech-signal-mcp` | `check_version_sync.py` | ja | 158, 160, 165 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `i14y-mcp` | `check_version_sync.py` | ja | 158, 160 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `i14y-mcp` | `check_version_sync.py` | ja | 165 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `lindas-mcp` | `check_version_sync.py` | ja | 158, 160 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `lindas-mcp` | `check_version_sync.py` | ja | 165 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `lobbywatch-mcp` | `check_version_sync.py` | ja | 152, 154 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `lobbywatch-mcp` | `check_version_sync.py` | ja | 159 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `meteoswiss-mcp` | `check_version_sync.py` | ja | 158, 160 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `meteoswiss-mcp` | `check_version_sync.py` | ja | 165 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `meteoswiss-mcp` | `ingest_climate_normals.py` | nein | 201, 231 | U+2192 | nur stderr | nicht gefahren |
| `meteoswiss-mcp` | `ingest_climate_normals.py` | nein | 271, 353 | U+2192, U+2264 | Abbruch | nicht gefahren |
| `news-monitor-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `openlex-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `parlament-mcp` | `check_version_sync.py` | ja | 137, 139 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `parlament-mcp` | `check_version_sync.py` | ja | 143 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `personakit-mcp` | `check_release_artifacts.py` | nein | 68, 86, 117, 121, 133, 141, 143 | U+2192, U+2260, U+2713, U+2717 | Abbruch | nicht gefahren |
| `personakit-mcp` | `validate_repo.py` | ja | 127, 132, 136, 137, 138, 139 | U+200D … U+1FAFF (52 verschiedene) | Eingabedatum | nicht gefahren |
| `personakit-mcp` | `validate_repo.py` | ja | 289, 367, 382, 413, 701, 780 | U+2192, U+2260, U+2717 | Abbruch | nicht gefahren |
| `register-mcp` | `check_version_sync.py` | ja | 161, 163, 167 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `register-mcp` | `check_version_sync.py` | ja | 238 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `register-mcp` | `check_version_sync.py` | ja | 240, 259 | U+2192 | nur stderr | Abbruch an anderer Zeile |
| `sbb-opendata-mcp` | `check_version_sync.py` | ja | 137, 139 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `sbb-opendata-mcp` | `check_version_sync.py` | ja | 143 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `seco-labor-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `srgssr-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-academic-libraries-mcp` | `check_version_sync.py` | ja | 158, 160 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-academic-libraries-mcp` | `check_version_sync.py` | ja | 165 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `swiss-courts-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-culture-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-democracy-mcp` | `check_version_sync.py` | ja | 137, 139 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-democracy-mcp` | `check_version_sync.py` | ja | 143 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `swiss-democracy-mcp` | `record_fixtures.py` | nein | 56, 172, 173, 174 (5 Texte) | U+FEFF | Eingabedatum | nicht gefahren |
| `swiss-efv-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-electricity-mcp` | `check_release_artifacts.py` | ja | 74, 92, 128, 132, 144, 152, 154 | U+2192, U+2260, U+2713, U+2717 | Abbruch | nicht gefahren |
| `swiss-electricity-mcp` | `check_version_sync.py` | ja | 161, 163 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-electricity-mcp` | `check_version_sync.py` | ja | 167, 238 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `swiss-electricity-mcp` | `check_version_sync.py` | ja | 240, 259 | U+2192 | nur stderr | Abbruch an anderer Zeile |
| `swiss-energy-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-environment-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-food-safety-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-food-safety-mcp` | `record_fixtures.py` | nein | 131 | U+FEFF | Eingabedatum | nicht gefahren |
| `swiss-holidays-mcp` | `check_version_sync.py` | ja | 158, 160 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-holidays-mcp` | `check_version_sync.py` | ja | 165 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `swiss-housing-mcp` | `check_release_artifacts.py` | ja | 68, 86, 122, 126, 138, 146, 148 | U+2192, U+2260, U+2713, U+2717 | Abbruch | nicht gefahren |
| `swiss-housing-mcp` | `check_version_sync.py` | ja | 158, 160, 165 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-ip-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-procurement-mcp` | `check_version_sync.py` | ja | 158, 160 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-procurement-mcp` | `check_version_sync.py` | ja | 165 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `swiss-procurement-mcp` | `record_fixtures.py` | nein | 552, 553, 554 | U+2192 | Datei, UTF-8 | nicht gefahren |
| `swiss-public-data-mcp` | `generate_promotion.py` | ja | 33 | U+1F34E, U+1F3E0, U+1F40D, U+1F427, U+1FA9F | Datei, UTF-8 | nicht gefahren |
| `swiss-public-data-mcp` | `generate_readme.py` | ja | 57, 64, 68, 69, 70, 105, 112, 116, 117, 118, 173, 175, 177, 254, 256, 260, 261, 262, 269, 270 (22 Texte) | U+2190 … U+1F9ED (11 verschiedene) | Datei, UTF-8 | nicht gefahren |
| `swiss-road-mobility-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-statistics-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-transport-mcp` | `check_version_sync.py` | ja | 158, 160, 164, 235 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `swiss-transport-mcp` | `check_version_sync.py` | ja | 237 | U+2192 | nur stderr | Abbruch an anderer Zeile |
| `swiss-transport-mcp` | `check_version_sync.py` | ja | 252, 264 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |
| `swisstopo-mcp` | `check_version_sync.py` | ja | 188, 190, 194, 198 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `termdat-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `wsl-envidat-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `zh-education-mcp` | `check_release_artifacts.py` | ja | 68, 86, 122, 126, 138, 146, 148 | U+2192, U+2260, U+2713, U+2717 | Abbruch | nicht gefahren |
| `zh-education-mcp` | `check_version_sync.py` | ja | 137, 139, 143 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `zh-education-mcp` | `record_fixtures.py` | nein | 121 | U+FEFF | Eingabedatum | nicht gefahren |
| `zurich-opendata-mcp` | `check_version_sync.py` | ja | 137, 139 | U+2192 | Abbruch | Exit 1, `UnicodeEncodeError` |
| `zurich-opendata-mcp` | `check_version_sync.py` | ja | 143 | U+2192 | Abbruch möglich | Abbruch an anderer Zeile |

`swiss-cultural-heritage-mcp` und `swiss-snb-mcp` führen keinen Kandidaten und enden in beiden Gates ohne `UnicodeEncodeError`.

### Zusatzwerte

Drei Spalten fehlen in der Tabelle, weil sie überall gleich sind: `.gitignore` deckt `__pycache__` in **45 von 45** Repos ab. `skip-magic-trailing-comma` ist in **0 von 45** gesetzt. Und jeder der 45 Checkouts war ohne Abweichung von seinem Commit. «Rat blank» heisst: `scripts/check_ruff_pin.py` rät zu einem `pip install` ohne Zielumgebung (`OPS-006`, fünfte Ausprägung). «Nicht erhoben» steht dort, wo die Datei fehlt. «Breite» ist die `line-length` aus `pyproject.toml`, abweichende Quellen stehen in Klammern.

| Repo | Commit | ruff-Pin | Pin-Quelle | Breite | Rat blank | cp1252-Test | `CLAUDE.md` | Teil 1 (sha256) |
|---|---|---|---|---:|---|---|---:|---|
| `amtsblatt-mcp` | `9fe4a6d997` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 401 | `243fa7db9afa` |
| `bag-epl-mcp` | `2e7c443eda` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 354 | `00c55617e747` |
| `bag-health-mcp` | `f9e8cbc40e` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 332 | `5dca43b01ac9` |
| `bakom-mcp` | `ccb2cf1a51` | 0.16.9 | pyproject.toml dev; .pre-commit-config.yaml rev | 100 | ja | nein | 626 | `8d5edb182b96` |
| `discover-swiss-mcp` | `63a394820e` | 0.16.9 | pyproject.toml dev | 100 | nicht erhoben | nein | fehlt | nicht erhoben |
| `eth-library-mcp` | `d0328f1dee` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 405 | `27975459f7e5` |
| `fedlex-mcp` | `7996a03862` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 353 | `5dca43b01ac9` |
| `global-education-mcp` | `26f7cd2972` | 0.16.9 | pyproject.toml dev | 120 | ja | nein | 341 | `ea1371307933` |
| `hn-tech-signal-mcp` | `466b237c3d` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 834 | `abcf3617397a` |
| `i14y-mcp` | `b3648417b0` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 565 | `ce5b3d75e8d8` |
| `lindas-mcp` | `b2eb274aee` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 468 | `1f62863199f0` |
| `lobbywatch-mcp` | `5219951a50` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 351 | `27975459f7e5` |
| `meteoswiss-mcp` | `e5cbc8b496` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 365 | nicht erhoben |
| `news-monitor-mcp` | `13d36d02a5` | 0.16.9 | pyproject.toml dev | 120 | ja | nein | 353 | `09cadc08598b` |
| `openlex-mcp` | `73d0360c15` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 457 | `ae3aea0346b1` |
| `parlament-mcp` | `48a55f7102` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 382 | `480d4bfcfc65` |
| `personakit-mcp` | `79576ea798` | 0.16.10 | requirements-lint.txt | 120 | nicht erhoben | nein | 34 | nicht erhoben |
| `register-mcp` | `3c7afb3650` | 0.16.9 | pyproject.toml dev; .pre-commit-config.yaml rev | 100 | ja | nein | 487 | `16393ce606e4` |
| `sbb-opendata-mcp` | `05743e843d` | 0.16.9 | pyproject.toml dev | 110 | ja | nein | 409 | `480d4bfcfc65` |
| `seco-labor-mcp` | `06593cf3ce` | 0.17.0 | pyproject.toml dev | 100 | ja | nein | 493 | `d7f0445d27a1` |
| `srgssr-mcp` | `113e86ef09` | 0.16.9 | pyproject.toml dev | 120 | ja | nein | 591 | `4d51ffe567be` |
| `swiss-academic-libraries-mcp` | `3e96fada42` | 0.16.9 | pyproject.toml dev; .pre-commit-config.yaml rev | 110 | ja | nein | 507 | nicht erhoben |
| `swiss-courts-mcp` | `7a1b7f4dc2` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 439 | nicht erhoben |
| `swiss-cultural-heritage-mcp` | `44223412cb` | 0.17.3 | pyproject.toml dev | 100 | ja | ja | 133 | `eb07a9fef05d` |
| `swiss-culture-mcp` | `f0248743be` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 459 | nicht erhoben |
| `swiss-democracy-mcp` | `c0477a9480` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 460 | nicht erhoben |
| `swiss-efv-mcp` | `6bcf7abc9d` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 340 | nicht erhoben |
| `swiss-electricity-mcp` | `2c4cbd6c51` | 0.16.9 | pyproject.toml dev; .pre-commit-config.yaml rev | 100 | ja | nein | 429 | nicht erhoben |
| `swiss-energy-mcp` | `119630a90e` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 343 | `5dca43b01ac9` |
| `swiss-environment-mcp` | `127fcb7cf0` | 0.17.3 | pyproject.toml dev | 100 | nicht erhoben | nein | 572 | `ac537bcc4255` |
| `swiss-food-safety-mcp` | `ad7c4b4464` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 332 | `5dca43b01ac9` |
| `swiss-holidays-mcp` | `455887947a` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 366 | `5dca43b01ac9` |
| `swiss-housing-mcp` | `416149ea5f` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 413 | `480d4bfcfc65` |
| `swiss-ip-mcp` | `d6d2d4071d` | 0.16.9 | pyproject.toml dev | 120 | ja | nein | 589 | `36ca92961ad8` |
| `swiss-procurement-mcp` | `43fd3b1b1f` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 438 | `7c7e43d11436` |
| `swiss-public-data-mcp` | `c904d5513b` | 0.16.9 | lint.yml | 100 (ruff.toml) | nicht erhoben | nein | 199 | nicht erhoben |
| `swiss-road-mobility-mcp` | `38cb288458` | 0.17.3 | pyproject.toml dev | 120 | ja | nein | 483 | `480d4bfcfc65` |
| `swiss-snb-mcp` | `9d352343a7` | 0.16.9 | pyproject.toml dev; .pre-commit-config.yaml rev | 88 (Vorgabe von ruff) | ja | ja | 379 | `ff104004e6c5` |
| `swiss-statistics-mcp` | `b3978e2573` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 352 | `67dcc662ae37` |
| `swiss-transport-mcp` | `e7241bb0e6` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 408 | `daba6e3de00d` |
| `swisstopo-mcp` | `020aede2d2` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 366 | `480d4bfcfc65` |
| `termdat-mcp` | `59394baa94` | 0.16.9 | pyproject.toml dev | 110 | ja | nein | 323 | `5dca43b01ac9` |
| `wsl-envidat-mcp` | `4c370e98fd` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 320 | `5dca43b01ac9` |
| `zh-education-mcp` | `9a385916d7` | 0.17.3 | pyproject.toml dev | 100 | ja | nein | 376 | `6c76e5ce6401` |
| `zurich-opendata-mcp` | `a3e3f642bc` | 0.16.9 | pyproject.toml dev | 100 | ja | nein | 436 | `20b3826793c7` |

Ausgezählt:

| | Verteilung |
|---|---|
| ruff-Pin | 32-mal 0.16.9, 11-mal 0.17.3, je einmal 0.16.10 (`personakit-mcp`) und 0.17.0 (`seco-labor-mcp`); in keinem Repo widersprechen sich zwei Quellen |
| `line-length` | 35-mal 100, 6-mal 120, 3-mal 110, 1-mal 88 (`swiss-snb-mcp`, Vorgabe von ruff) |
| Rat blank | 41 von 41 mit `check_ruff_pin.py`; vier Repos ohne die Datei |
| `CLAUDE.md` | 44 Dateien, 34 bis 834 Zeilen; `discover-swiss-mcp` hat keine |
| Teil 1 | 35 Dateien mit der Überschrift, **24 verschiedene Fassungen**; die grössten gleichen Gruppen haben sieben und fünf Repos. Neun Dateien führen keine Überschrift «Teil 1», auch `swiss-academic-libraries-mcp` nicht, das sie im Vorspann nennt |

### Was nicht erhoben ist

- **Zeichen, die erst zur Laufzeit entstehen:** gelesene Dateien, Ausgaben von Subprozessen, `chr(...)`. `validate_repo.py` druckt etwa Überschriften aus dem README, in denen es Emoji sucht.
- **Texte ausserhalb von `scripts/` im Wurzelverzeichnis.** Das Unterprojekt `parlament-mcp/openparldata-mcp` hat ein eigenes `scripts/`. `src/` und Skripte in JavaScript zählen ebenfalls nicht dazu.
- **Das Verhalten der Skripte, die der Sweep nicht fährt.** Für `check_release_artifacts.py`, `validate_repo.py` und die vier Skripte ohne automatischen Aufruf ist der Abbruch gelesen, nicht gelaufen.
- **Der Pfadtrenner**, die zweite Hälfte der siebten Ausprägung.
- **ruff-Versionen in `uv.lock`.** Erhoben sind die deklarierten Pins.
- **Wie sich die 24 Fassungen von Teil 1 unterscheiden.** Der Hash sagt nur, dass sie es tun. Die Überschrift zählt mit.

### Herkunft der zwei kopierten Skripte (Nachtrag vom 2026-11-22)

`check_release_artifacts.py` und `validate_repo.py` stammen aus dem Skill `github-repo`. Verglichen mit `main` von `github-repo-skill` (`afe2461`), Zeilenenden ausgenommen:

| Datei | Repos | Verhältnis zum Skill |
|---|---|---|
| `check_release_artifacts.py` | `discover-swiss-mcp`, `swiss-housing-mcp`, `zh-education-mcp` | inhaltsgleich |
| `check_release_artifacts.py` | `swiss-electricity-mcp` | inhaltsgleich bis auf sechs Docstring-Zeilen, die die Herkunft nennen |
| `check_release_artifacts.py` | `personakit-mcp` | inhaltsgleich bis auf einen Zeilenumbruch von ruff |
| `validate_repo.py` | `discover-swiss-mcp` (672 Zeilen), `personakit-mcp` (791) | andere Fassungen; `main` hat 841 |

**Ein Test hält die Zeichen fest.** `swiss-electricity-mcp`, `tests/test_release_gate.py`, verlangt in sechs Asserts (Zeilen 99 bis 158) U+2713, U+2717 und U+2260 im Meldungstext. Stufe 5 muss sie im selben PR anpassen. In den übrigen 44 Repos verlangt kein Assert im Testcode der Skripte eines der ersetzten Zeichen. Die Tests im Skill selbst sind nicht geprüft.

Auf `main` stehen die Zeichen in beiden Dateien noch. Wer nur die Kopien ändert, bekommt sie mit der nächsten Kopie zurück. `swiss-electricity-mcp` verlangt das im Docstring auch ausdrücklich: Wer die Logik ändert, ändert sie auch im Skill.

### Rollout-Plan (nicht ausgeführt)

**Grundsatz.** Geändert werden nur Zeichenketten, die unter «Abbruch» oder «Abbruch möglich» stehen. Kein Suchen und Ersetzen über die Datei: Kommentare, Docstrings, Eingabedaten und UTF-8-Dateien bleiben. `->` ersetzt U+2192, `<=`, `>=` und `!=` ersetzen U+2264, U+2265 und U+2260. Für U+2713 und U+2717 ist ein Wort zu wählen (siehe offene Entscheide).

| Stufe | Repos | Was | Warum an dieser Stelle |
|---|---|---|---|
| 0 | dieses Repo | Vorlage aus `OPS-005` Modus 5 nachziehen — **erledigt am 2026-11-22**, siehe den Abschnitt darüber | Ihr zweiter Test verlangte, dass jedes erwähnte Skript in der Liste steht. Er war in **45 von 45** Repos rot, meist wegen `classify_live_run.py` (40), das Argumente braucht |
| 1 | `amtsblatt-mcp` | Pilot: 3 Zeichenketten, Test, Gegenprobe | in `OPS-005` als offen genannt, und seine Datei steht für die grösste Familie |
| 2 | die 22 übrigen der 23er-Familie, dazu `eth-library-mcp`, `swiss-statistics-mcp` | dieselben 3 Stellen | Der Code (ohne Docstrings) ist in den 23 identisch. Die zwei anderen weichen an den drei Stellen nicht ab |
| 3 | `fedlex-mcp`, `hn-tech-signal-mcp`, `i14y-mcp`, `lindas-mcp`, `meteoswiss-mcp`, `swiss-academic-libraries-mcp`, `swiss-holidays-mcp`, `swiss-housing-mcp`, `swiss-procurement-mcp`, dazu `lobbywatch-mcp` | dieselben 3 Stellen, andere Zeilenform | zweite Familie. `lobbywatch-mcp` prüft die Datei in der CI bei allen vier Breiten |
| 4 | `swisstopo-mcp` (4 Stellen), `bakom-mcp`, `register-mcp`, `swiss-electricity-mcp`, `swiss-transport-mcp` (je 4 bis 6) | Einzelvarianten, von Hand | Die Labels der ruff-Pins gehen je nach Zweig nach stdout oder stderr |
| 5 | `discover-swiss-mcp`, `personakit-mcp`, `swiss-electricity-mcp`, `swiss-housing-mcp`, `zh-education-mcp` | `check_release_artifacts.py`, `validate_repo.py` | nach dem Skill `github-repo`, sonst kommt das Zeichen mit der nächsten Kopie zurück |
| — | `swiss-public-data-mcp`, `swiss-cultural-heritage-mcp`, `swiss-snb-mcp` | nichts an den Ausgabe-Strings | kein Abbruch |

**Welcher Test dazukommt.** `tests/test_gates_cp1252.py` nach dem Pass-Pattern aus `OPS-005`, mit `GATES` gleich den Gates des Repos, die ohne Argumente und Netz laufen und nichts schreiben, und `NICHT_GEFAHREN` für den Rest mit Grund. Die zwei Listen unterscheiden sich je Repo, der übrige Text nicht. Je Repo gehört die Gegenprobe in den PR: mit dem alten Zeichen rot, mit dem neuen grün. Für `check_release_artifacts.py` braucht der Test ein Wegwerf-Wheel in `tmp_path`.

**Was der Trockenlauf zeigt.** Der Ersatz lief an Kopien ausserhalb des Checkouts, über alle 40 betroffenen `check_version_sync.py`:

| Nachweis | Ergebnis |
|---|---|
| Gate vorher, UTF-8 / cp1252 | 40-mal Exit 0 / 40-mal Exit 1 mit Traceback |
| Gate nachher, UTF-8 / cp1252 | 40-mal Exit 0 / 40-mal Exit 0 |
| `ruff format --check` und `ruff check` mit Pin und Konfiguration des Repos | 40 von 40 ohne Befund |
| `ruff format --check` bei 88, 100, 110 und 120 | unverändert gegenüber vorher: 10 Dateien still, 26 rot bei 88, 4 rot bei 88, 110 und 120 |
| Testvorlage bei 88, 100, 110, 120 unter 0.16.9, 0.16.10, 0.17.0, 0.17.3 | 16 von 16 ohne Befund, für die alte wie für die neue Fassung |
| Tests, die den alten Meldungstext von `check_version_sync.py` verlangen | keine |

**Wie die Regeln aus [`SKILL.md`](../SKILL.md#portfolio-hygiene-ein-commit-33-repos) eingehalten werden:**

- *Schmalste Breite.* Gemeinsam ausgerollt wird nur die Testdatei, und die Vorlage hält alle vier Breiten. Die Listen je Repo stehen mit einem Eintrag pro Zeile und Schlusskomma. Das bleibt bei jeder Breite stehen, weil kein Repo `skip-magic-trailing-comma` setzt. `check_version_sync.py` wird je Repo an Ort geändert und nicht kopiert. Die längste geänderte Zeile wächst von 90 auf 91 Spalten. 30 Dateien sind schon heute nicht kopiertauglich. Das ändert dieser Rollout nicht.
- *Werkzeugversion.* Jedes Repo wird mit seinem eigenen Pin geprüft, aus seiner eigenen `.venv`. Der Rollout hebt keinen Pin.
- *Mechanischer Nachweis.* Die Menge der Zeichenketten vor und nach der Änderung muss bis auf den Ersatz gleich sein. Im Trockenlauf galt das 40-mal.
- *Getrennte Commits.* Ausgabe-Strings mit Test, Ratstext, alles Weitere je für sich.
- *Offene Pull Requests.* Die Änderung formatiert nichts um und hängt keinen offenen PR am Zielbranch ab. Konflikte sind nur dort zu erwarten, wo ein PR dieselben Zeilen anfasst.
- *Standard-Branch.* Drei Klone stehen auf `master`.

**Was sich mitnehmen lässt:**

- **Ratstext von `check_ruff_pin.py`** (41 Repos): `uv pip install --python .venv -e ".[dev]"`. Derselbe PR, eigener Commit. In 39 Repos ist es eine einzelne Konstante `_INSTALL`, `meteoswiss-mcp` und `swiss-snb-mcp` haben je zwei Stellen. Kein Test verlangt den alten Rat. Auch `swiss-cultural-heritage-mcp` und `swiss-snb-mcp` sind hier betroffen, obwohl sie keinen Abbruch mehr haben.
- **`.gitignore`**: nichts zu tun, 45 von 45 decken `__pycache__` ab.

**Was besser getrennt bleibt:**

- **Kurzform von `CLAUDE.md` Teil 1.** 24 Fassungen in 35 Repos sind kein mechanischer Eingriff. `swiss-cultural-heritage-mcp` führt bereits eine Kurzform mit `docs/claude/` (133 Zeilen) und kann als Vorlage dienen. Jede Fassung ist vorher auf eigenes Wissen zu lesen.
- **Vereinheitlichen der ruff-Pins.** Ein Bump ist eine eigene, gemessene Entscheidung.
- **Pfadtrenner** (`as_posix()`): zuerst erheben.
- **Skripte ohne automatischen Aufruf** (`measure_coverage_matrix.py`, `p2_anchor_run.py`, `ingest_climate_normals.py`): kein Gate, also kein `OPS-005`-Befund.

### Offene Entscheide

1. **Vorlage in `OPS-005`:** entschieden am 2026-11-22 für die Ausnahmeliste mit Begründung und umgesetzt.
2. **U+2713 und U+2717:** `OK` und `FEHLER`, oder `[ok]` und `[x]`? Betrifft fünf `check_release_artifacts.py` und zwei `validate_repo.py`. *Vorschlag:* `OK` und `FEHLER`, lesbar ohne Legende.
3. **`check_release_artifacts.py` und `validate_repo.py`:** zuerst im Skill `github-repo` ändern und neu kopieren, oder direkt in den fünf Repos? *Vorschlag:* zuerst im Skill; die Herkunft ist belegt (Nachtrag oben).
4. **Skripte ohne automatischen Aufruf:** mitnehmen oder lassen? *Vorschlag:* lassen. Kein Gate, also kein `OPS-005`-Befund.
5. **Ratstext im selben PR** oder als eigener Rollout über 41 Repos? *Vorschlag:* derselbe PR, eigener Commit; nur `swiss-cultural-heritage-mcp` und `swiss-snb-mcp` brauchen dafür einen eigenen PR.
6. **`CLAUDE.md` Teil 1:** eigener Auftrag, ja oder nein? Und gilt die Fassung aus `swiss-cultural-heritage-mcp` als Vorlage? *Vorschlag:* eigener Auftrag; die Vorlagenfrage gehört dorthin.
7. **Umfang:** 42 PRs in einem Zug, oder nach dem Pilot pausieren? *Vorschlag:* nach dem Pilot pausieren.
8. **`v3.1.0` ohne Abschnitt:** am 2026-11-22 nachgetragen.

Die Vorschläge sind keine Entscheide. Push, Pilot und Rollout sind nicht freigegeben.

### Herkunft der Zahlen

| Zahl | Herkunft |
|---|---|
| 45 Repos, 230 Skripte, 164 Gates, 7 / 3 / 236 | **gemessen** — Sweep über den lokalen Portfolio-Checkout, Commits in der Tabelle der Zusatzwerte |
| Einstufungen, 163 / 20 / 26 / 19 / 8 | **gelesen** — jede Variante der Dateien einmal vollständig, Kopien über den Syntaxbaum ohne Docstrings gruppiert. «Abbruch möglich» bei `check_version_sync.py` gegen die heutige Ausgabe unter UTF-8 gehalten |
| 40 bestätigte Läufe | **gemessen** — Exit-Code und stderr je Gate |
| 41 grüne `check_ruff_pin.py` | **gemessen** — drei Läufe mit ruff 0.16.9, 0.17.3 und 0.17.0 |
| Checkout unverändert | **gemessen** — Grösse und Änderungszeit aller 7481 Dateien samt `.git` vor dem ersten und nach dem letzten Lauf des Sweeps gleich. Ein `git status` je Klon vor dieser Messung kann deren `.git/index` aufgefrischt haben; Commits und Arbeitsbaum sind davon nicht berührt |
| Trockenlauf | **gemessen** — an Kopien ausserhalb des Checkouts; er belegt den Ersatz, nicht die Testsuiten der Repos. Die liefen nicht |
| 45 von 45 beim zweiten Vorlagentest | **gemessen** — der reguläre Ausdruck der Vorlage gegen die Workflows jedes Repos. Er zählt auch Kommentare |

---

## `v3.2.0` — 2026-11-21 — `OPS-005` und `OPS-006` erweitert, `IDENT-003` ohne Pfeil

### Was gefeuert hat

**Nichts.** Der Abschnitt steht trotzdem hier: Eine Katalogänderung, die in dieser Datei fehlt, sähe aus wie eine, die niemand gegen §5 geprüft hat.

| Änderung | §5-Prüfung | Ergebnis |
|---|---|---|
| `IDENT-003`: `->` statt Pfeil U+2192 in Vorlage und Pass-Kriterium | `severity: medium`. §5 greift nur bei `critical` oder `high` | **feuert nicht** |
| `OPS-005`: siebte Ausprägung, Modus 5, neues Pass-Kriterium | Formal Fall **c)** bei einem `high`-Check, aber `adoption: advisory`: Ein Advisory-Finding blockiert nicht, also stützte sich kein `production_ready: true` darauf, dass es fehlte | **feuert nicht** |
| `OPS-006`: fünfte Ausprägung, neues Pass-Kriterium | Dieselbe Lage: `high`, aber `advisory` | **feuert nicht** |
| `applies_when`, `adoption`, `spec_baseline` | bei allen drei unverändert (a, b, d, e) | **feuert nicht** |

**Welche Repos betroffen sind, steht hier nicht, und das ist Absicht.** Gemessen sind drei Fälle: `swiss-snb-mcp` und `swiss-cultural-heritage-mcp` (beide behoben) sowie `amtsblatt-mcp` (offen). Wie viele Server sonst ein Gate mit einem Pfeil U+2192 in der Ausgabe oder einen Gate-Rat ohne Zielumgebung führen, ist **nicht erhoben**. Die Liste folgt aus einem Sweep mit `OPS-005` Modus 5 und `OPS-006` Remediation-Schritt 6 über das Portfolio. Eine Liste, die vor dem Sweep hier stünde, wäre geschätzt und nicht gemessen. Bei einer Promotion auf `enforced` (§5d) ist genau diese Zahl zu erheben.

*Nachtrag 2026-11-22:* Erhoben für beide Checks, siehe den cp1252-Sweep im Abschnitt darüber. `amtsblatt-mcp` ist weiterhin offen.

---

## `v3.1.0` — 2026-10-04 — der Katalog ist derselbe (nachgetragen am 2026-11-22)

### Was gefeuert hat

**Nichts.** Der Abschnitt fehlte bis zum 2026-11-22. Ein Release, das hier nicht auftaucht, ist von einem Release ohne §5-Prüfung nicht zu unterscheiden.

| Auslöser | §5-Prüfung | Ergebnis |
|---|---|---|
| **a)** bis **d)** Severity, Reichweite, Prüfkriterium, Adoptionsstufe | `checks/` ist in `v3.0.0` und `v3.1.0` derselbe Git-Baum (`e1cde2748398`), also Byte für Byte gleich | **feuert nicht** |
| **e)** Spec-Baseline, Katalogseite | derselbe Baum; in `SKILL.md` haben sich drei Zeilen geändert (Versionszahl im Beispiel, `audit/5` statt Check 5, Qualitätskette), keine in [§2.7](../SKILL.md#27-spec-baseline-welcher-protokollstand-gemessen-wird) | **feuert nicht** |
| **e)** Serverseite: Wechsel von `mcp_spec_version` | für das Fenster vom 2026-08-11 bis 2026-10-04 **nicht erhoben** | offen |

Weil der Baum gleich ist, ist auch der Katalog-Hash gleich. Läufe gegen `v3.0.0` und `v3.1.0` bleiben vergleichbar.

---

## Reihenfolge zu §5e — 39 Server in fünf Stufen (2026-08-19)

Der Nachtrag darunter stellt fest, **dass** 39 Server unter §5e stehen. Er sagt nichts darüber, in welcher Reihenfolge. Wie schon bei `v2.0.0` entscheidet damit nicht das *Ob*, sondern das *Wann*: §5 Punkt 4 verlangt ausdrücklich **kein** automatisches Reaudit, sondern «bei nächstem Refactoring oder geplantem Re-Audit».

Sortiert ist nach **gestapelten Auslösern**, innerhalb einer Stufe nach offenen Findings, dann nach Audit-Alter. Alter gerechnet auf den 2026-08-19.

Zwei Dinge stehen ausdrücklich **nicht** in der Sortierung. Severity: Sie ist bei allen 39 dieselbe, weil derselbe Auslöser greift. Und der `Prio`-Wert aus dem Tracker: Er mischt Reife und Risiko für die *Erst*-Triage und beantwortet eine andere Frage als «wessen bestehendes Verdikt trägt am wenigsten».

### Stufe 1 — §5e **und** `SEC-003` (4)

`Auth-Modell: API-Key`. Bei ihnen greift zusätzlich der weiter unten noch offene §5c-Auslöser aus `v2.0.0`: `SEC-003` kannte den `.well-known`-Discovery-Weg nach RFC 9728 nicht. Zwei Auslöser auf demselben Server, und der zweite betrifft die Auffindbarkeit des Autorisierungsservers.

| Server | letztes Audit | Alter | offene Findings |
|---|---|---:|---:|
| `news-monitor-mcp` | 2026-05-13 | 98 d | 17 |
| `amtsblatt-mcp` | 2026-07-30 | 20 d | 12 |
| `register-mcp` | 2026-05-21 | 90 d | 0 |
| `eth-library-mcp` | 2026-05-28 | 83 d | 0 |

### Stufe 2 — §5e und **extern genutzt** (5)

`Produktiv genutzt: ja-extern`. Nicht mehr Auslöser als Stufe 4, aber die grösste Reichweite, wenn ein Verdikt nicht trägt: Hier sitzt jemand ausserhalb des Portfolios auf dem Ergebnis.

| Server | letztes Audit | Alter | offene Findings |
|---|---|---:|---:|
| `zurich-opendata-mcp` | 2026-05-10 | 101 d | 24 |
| `sbb-opendata-mcp` | 2026-06-04 | 76 d | 10 |
| `swiss-electricity-mcp` | 2026-06-03 | 77 d | 2 |
| `swiss-courts-mcp` | 2026-05-29 | 82 d | 0 |
| `swisstopo-mcp` | 2026-07-27 | 23 d | 0 |

### Stufe 3 — §5e und überholter Katalogstand (2)

Beide stehen schon in `v2.0.0` unter «Stufe 2 — Audit gegen einen überholten Katalogstand». §5e kommt jetzt obendrauf; bei ihnen ist es der dritte Auslöser.

| Server | letztes Audit | Alter | offene Findings |
|---|---|---:|---:|
| `swiss-housing-mcp` | 2026-07-26 | 24 d | 21 |
| `lindas-mcp` | 2026-07-26 | 24 d | 11 |

### Stufe 4 — §5e allein (28)

| Server | letztes Audit | Alter | offene Findings |
|---|---|---:|---:|
| `bag-health-mcp` | 2026-05-31 | 80 d | 40 |
| `swiss-cultural-heritage-mcp` | 2026-06-02 | 78 d | 21 |
| `hn-tech-signal-mcp` | 2026-05-12 | 99 d | 11 |
| `srgssr-mcp` | 2026-05-05 | 106 d | 9 |
| `swiss-holidays-mcp` | 2026-07-24 | 26 d | 8 |
| `swiss-democracy-mcp` | 2026-06-02 | 78 d | 7 |
| `swiss-environment-mcp` | 2026-07-25 | 25 d | 6 |
| `swiss-procurement-mcp` | 2026-07-30 | 20 d | 6 |
| `swiss-snb-mcp` | 2026-05-12 | 99 d | 4 |
| `swiss-road-mobility-mcp` | 2026-06-03 | 77 d | 4 |
| `openlex-mcp` | 2026-05-29 | 82 d | 2 |
| `fedlex-mcp` | 2026-06-03 | 77 d | 2 |
| `wsl-envidat-mcp` | 2026-05-28 | 83 d | 1 |
| `swiss-energy-mcp` | 2026-06-03 | 77 d | 1 |
| `swiss-transport-mcp` | 2026-06-03 | 77 d | 1 |
| `bakom-mcp` | 2026-05-09 | 102 d | 0 |
| `lobbywatch-mcp` | 2026-05-09 | 102 d | 0 |
| `meteoswiss-mcp` | 2026-05-20 | 91 d | 0 |
| `swiss-statistics-mcp` | 2026-05-20 | 91 d | 0 |
| `global-education-mcp` | 2026-05-21 | 90 d | 0 |
| `swiss-culture-mcp` | 2026-05-27 | 84 d | 0 |
| `parlament-mcp` | 2026-05-30 | 81 d | 0 |
| `zh-education-mcp` | 2026-05-30 | 81 d | 0 |
| `swiss-ip-mcp` | 2026-06-03 | 77 d | 0 |
| `swiss-academic-libraries-mcp` | 2026-07-20 | 30 d | 0 |
| `termdat-mcp` | 2026-07-20 | 30 d | 0 |
| `i14y-mcp` | 2026-07-24 | 26 d | — * |
| `bag-epl-mcp` | 2026-07-26 | 24 d | 0 |

\* `i14y-mcp` führt der Tracker als `Triagiert` mit leeren Findings — siehe die Korrektur unten.

### Stufe 5 — kein §5e (3)

`seco-labor-mcp`, `swiss-efv-mcp`, `swiss-food-safety-mcp` hängen über `fastmcp` 3.x an `mcp<2.0` und erreichen `2026-07-28` nicht. §5e greift bei ihnen nicht. Der §5c-Auslöser `OBS-001` aus `v2.0.0` gilt trotzdem — der hat `applies_when: always` und betrifft alle 42.

---

## Zwei Korrekturen an dieser Datei, aus derselben Erhebung

### `i14y-mcp` ist auditiert, und zwar zweimal

Der `v2.0.0`-Abschnitt führt ihn unter «Nicht in der Warteschlange» mit der Begründung «Noch nie auditiert — es gibt kein Ergebnis, das ungültig werden könnte». Im Repo liegen zwei Läufe: `2026-07-23T151450-Z-i14y-mcp` und `2026-07-24T091742-Z-i14y-mcp`, beide mit `skill_version: 1.0.0`, der zweite mit **`production_ready: true`** und 36 pass / 0 fail / 5 partial.

Beide datieren **vor** dem 2026-08-04. Der Satz war also nicht veraltet, sondern schon beim Schreiben falsch. Der Tracker führt ihn bis heute als `Triagiert` mit leerem Findings-Feld; das ist die Quelle, aus der die Aussage stammt, und sie war nicht gegen das Repo gehalten.

Er steht deshalb oben in Stufe 4 und nicht mehr aussen vor. Sein Verdikt ist genau die Sorte, die §5e trifft: ein `production_ready: true`, gemessen gegen die Katalog-Hälfte, die sein Protokoll nicht mehr beschreibt.

### `seco-labor-mcp` — der Audit fand statt, veröffentlicht wurde er nie

Der einzige Server ohne ermittelbares Audit-Datum, und der Grund ist kein Namensschema: Sein `audits/`-Verzeichnis enthält genau **eine** Datei, eine `README.md` mit dem Satz «At least one MCP server audit has been completed. Detailed audit reports, metadata, and remediation notes can be added here as Markdown files.»

**Korrigiert am 2026-08-19.** Hier stand zuvor, drei Stellen behaupteten ein Audit und die Evidenz dazu sei ein Satz, der sagt, dass Evidenz hinzugefügt werden *könnte* — mit dem Schluss, fällig sei ein Erst-Audit. Das war voreilig, und der Beleg dagegen lag im Tracker, in einem Feld, das ich beim Schreiben nicht gelesen hatte. Das `Notizen`-Feld führt den Lauf aus:

> «Audit-Zyklus mit mcp-audit-skill abgeschlossen (2026-05-26). 13 Findings adressiert: 2 HIGH (SDK-001 Lifespan/OBS-002 Masking, SEC-016 Loopback-Default), 4 MEDIUM (Datenintegrität ×2, SEC-004 SSRF, OBS-001 Error-Split), 3 LOW … und 4 Re-Audit-LOW … Geliefert über 6 PRs (#1–#7 …). Tests 34 → 69, alle CI-Runs grün, 0 Reverts. SSE bindet jetzt auf 127.0.0.1, Live-CSV-Parsing in 3 Tools mit Snapshot-Fallback, SSRF-Guard mit IP-Validierung + `follow_redirects=False`. Release v0.3.0 auf PyPI.»

Datum, Findings nach Severity, PR-Nummern, Testzahlen. `Abgeschlossen` mit 0 offenen Findings ist damit **belegt** und nicht behauptet — 13 wurden gefunden und geschlossen. Ein Erst-Audit ist nicht fällig.

**Die Lücke ist eine andere, und sie liegt nicht im Tracker.** Der Report aus dem Mai wurde nie ins Repo gestellt. `portfolio.json` führt den Server als `audit: published`, und dasselbe Dokument setzt `published_evidence_recommended: true` — die publizierte Evidenz fehlt trotzdem. Das ist ein Veröffentlichungsdefizit, kein fehlendes Audit, und es lässt sich nicht durch eine Statusänderung beheben, sondern nur dadurch, dass der Report nachgereicht wird.

Kein §5-Auslöser bleibt es so oder so: Ein Ergebnis, das ungültig werden könnte, gibt es hier nicht — nicht weil keins existiert, sondern weil `seco-labor-mcp` über `fastmcp` 3.x an `mcp<2.0` hängt und §5e ihn nicht erreicht (Stufe 5).

**Warum der Fehler möglich war:** Ich habe die Repos gemessen und den Tracker nur nach den Feldern gefragt, die in die Sortierung eingehen — `Auth-Modell`, `Findings`, `Produktiv genutzt`. `Notizen` war nicht in der Abfrage, und ein Feld, das man nicht abfragt, widerspricht auch nicht. Dieselbe Form wie die Verzeichnisfalle eine Ebene tiefer: Die Erhebung fand nichts, weil sie an der Stelle nicht gesucht hat.

### Herkunft der Zahlen

| Zahl | Herkunft |
|---|---|
| letztes Audit-Datum je Server | **gemessen** — über alle 42 Repos, Datum aus Verzeichnis- und Dateinamen im jeweiligen Audit-Verzeichnis, ersatzweise aus dem Kopf des Reports |
| das Audit-Verzeichnis selbst | **gemessen** — aus `audit_evidence` in `portfolio.json`, nicht angenommen. Es gibt drei Namen (`audits/` 40×, `docs/audit/` 2×, `audit/` 1×) und drei Layouts (`<datum>-<name>/`, Run-ID-Verzeichnisse, flache `.md`-Dateien) |
| **Gegenprobe dazu** | Ein erster Lauf suchte nur `audits/`-Unterverzeichnisse im Run-ID-Format und meldete **zwölf** Server als «nie auditiert». Alle zwölf haben Evidenz. Ein zu enges Muster findet nichts und sieht aus wie ein sauberes Ergebnis — dieselbe Klasse wie die Datumsfalle im Nachtrag darunter, und der Grund, warum die Verzeichnisse aus dem Index kommen statt aus einer Annahme |
| Auth-Modell, Nutzung, Findings | **gemessen** — Abfrage gegen den Audit-Tracker am 2026-08-19. Abgefragt wurden nur die Felder, die in die Sortierung eingehen; `Notizen` war **nicht** dabei, und genau dort stand der Beleg, der den `seco-labor-mcp`-Absatz zuerst falsch machte |
| 39 / 3 auf den beiden Baselines | **gemessen** — siehe «Herkunft der Zahlen» im Nachtrag darunter |
| `i14y-mcp` | **gemessen** — `summary.json` beider Läufe: 44 Checks, 36/0/5/3, `production_ready: true`, fünf Findings mit Severity |
| `seco-labor-mcp` | **gemessen, in zwei Schritten** — erst der vollständige Inhalt des `audits/`-Verzeichnisses (eine README), dann das `Notizen`-Feld des Trackers, das den Lauf vom 2026-05-26 mit Findings, PR-Nummern und Testzahlen ausführt. Der erste Schritt allein trug den Schluss nicht, den er zuerst getragen hat |

---

## §5e, Nachtrag vom 2026-08-17 — die Zahl war zwei, gemessen sind es 39

Der Abschnitt darunter nennt **zwei** Server unter §5e. Diese Zahl bleibt dort stehen, und sie ist auch nicht falsch — sie zählt etwas anderes, als sie zu zählen schien. Korrigiert wird sie hier, nicht dort: Eine Zahl zurückzudatieren macht den Irrtum unsichtbar, und die Datei lebt davon, dass man ihr ansieht, was wann bekannt war.

### Was gezählt wurde und was hätte gezählt werden müssen

| | Zahl | Was sie misst |
|---|---:|---|
| `MCP_PROTOCOL_VERSION = "2026-07-28"` im Quelltext | **2** | Server, die den Protokollstand **deklarieren**, gegen den sie getestet sind — das `ARCH-012`-Artefakt |
| `mcp>=2.0.0,<3` in `pyproject.toml` | **39** | Server, die auf dem Stand **arbeiten**, weil das SDK ihn aushandelt |

Der Abschnitt darunter schrieb «Server, die heute den neuen Stand **sprechen**: 2». Gezählt waren Deklarationen. Sprechen können ihn 39 — und welcher der beiden Sätze für `MCP-Spec-Version` gilt, entscheidet §2.7: gefragt ist der Protokollstand, gegen den gemessen wird, nicht die Anzahl der Selbstauskünfte.

An der installierten `mcp 2.0.0` nachgesehen: `LATEST_PROTOCOL_VERSION = 2026-07-28`, `MODERN_PROTOCOL_VERSIONS = ('2026-07-28',)`, `SUPPORTED_PROTOCOL_VERSIONS` reicht von `2024-11-05` bis `2026-07-28`.

**Die drei Ausnahmen sind keine Lücke.** `seco-labor-mcp`, `swiss-efv-mcp` und `swiss-food-safety-mcp` hängen an `fastmcp` 3.x, und das zieht laut dem Kommentar in `seco-labor-mcp` selbst `mcp<2.0` (aufgelöst 1.29.0). Sie erreichen `2026-07-28` nicht; ihr `2025-11-25` ist belegt und bleibt.

### Der Tracker steht jetzt darauf

Am 2026-08-17 gesetzt: **39 Zeilen auf `2026-07-28`**, 3 auf `2025-11-25`. Damit trägt §5e mit seiner Reichweite «pro Server, bei seiner Migration» nicht mehr zwei Server, sondern **39** — nicht weil sich etwas bewegt hätte, sondern weil ihr Eintrag jetzt sagt, worauf sie arbeiten. Ihr letztes Audit hat gegen die andere Katalog-Hälfte gemessen.

**Was sich am Prüfumfang ändert, gemessen an `v3.0.0`:**

| | Checks | |
|---|---:|---|
| fallen weg (`2025-11-25`-only) | 5 | `SCALE-002`, `SCALE-003`, `SCALE-007`, `SDK-004`, `SEC-009` — alle `enforced`, `SEC-009` `critical` |
| kommen dazu (`2026-07-28`-only) | 11 | `ARCH-015`–`ARCH-018`, `ARCH-020`, `ARCH-021`, `HITL-006`, `SCALE-008`, `SCALE-010`, `SEC-025`, `SEC-027` |

**Kein Verdikt kippt.** Alle elf neuen sind `adoption: advisory` — null davon `enforced` —, und ein Check, der wegfällt, kann ein `pass` nicht in ein `fail` verwandeln. Das ist dieselbe Begründung wie bei den vierzehn Migrations-Checks in `v2.0.0`: Was sich ändert, ist der Inhalt künftiger Findings, nicht die Gültigkeit vergangener Verdikte. Die Server stehen unter §5e, weil gegen die falsche Hälfte gemessen wurde — nicht, weil ein Verdikt fiele.

### Zwei Messfallen, beide zugeschlagen

Die erste steht im Abschnitt darunter: `2026-07-28` ist hier auch ein gewöhnliches Datum, und ein Scan über die Zeichenkette hätte `swiss-environment-mcp` (`LSV_VERIFIED_ON`) mitgezählt.

Die zweite kam bei dieser Erhebung dazu. Ein Parser, der den `dependencies`-Block über `^dependencies\s*=\s*\[(.*?)^\]` schnitt, meldete **36** statt 37 Servern und schob `lindas-mcp` zu den `fastmcp`-Repos. Dessen Liste steht auf **einer Zeile** (`dependencies = ["mcp>=2.0.0,<3", …]`), es gibt also kein `]` am Zeilenanfang — der Server fiel still heraus. Aufgefallen ist es nur, weil zwei Läufe verschiedene Zahlen nannten und die Differenz nachgesehen statt gemittelt wurde. Gegengeprüft mit `tomllib` und einem rohen `grep`: beide sagen 39.

### Nebenbei im Tracker behoben

`swiss-housing-mcp` trug vier leere Pflichtfelder — `Transport`, `Auth-Modell`, `Schreibzugriff`, `Deployment` — bei `Audit-Status: Abgeschlossen` und 21 Findings. §1.1 verlangt, dass ein Audit bei fehlendem Pflichtfeld gestoppt wird; hier lief es. Die Werte sind aus dem Repo inferiert (Weg C) und eingetragen. Kontrollabfrage danach: 42 Zeilen, **0 mit leerem Pflichtfeld**.

Beim `Deployment` steht eine Entscheidung drin, die man kennen muss: Deployment-Artefakte gibt es in dem Repo keine — kein Dockerfile, keine `render.yaml`, kein `Procfile`. `Render` und `Railway` stehen nur in der README. Eingetragen sind sie trotzdem, weil `is_cloud_deployed` daraus abgeleitet wird und neun Cloud-Checks daran hängen: `local-stdio` allein hätte sie still übersprungen, bei einem Server, der HTTP binden kann.

### Herkunft der Zahlen

| Zahl | Herkunft |
|---|---|
| 39 Server auf `mcp>=2.0.0,<3` | **gemessen** — `pyproject.toml` aller 43 Repos mit `tomllib` geparst, `project.dependencies` gefiltert. Gegenprobe mit einem rohen `grep` über dieselbe Menge: ebenfalls 39 |
| 3 Server auf der 1.x-Linie | **gemessen** — dieselben Dateien, `fastmcp` statt `mcp` in den Dependencies; der Zusammenhang zu `mcp<2.0` steht im Kommentar von `seco-labor-mcp` |
| SDK-Konstanten | **gemessen** — an der installierten `mcp 2.0.0` ausgelesen, nicht aus der Dokumentation zitiert |
| 5 / 11 Checks je Baseline | **gemessen** — Frontmatter aller 120 Checks auf `HEAD` |
| 0 der 11 sind `enforced` | **gemessen** — `adoption` derselben elf Checks; die Zahl entscheidet, ob dieser Eintrag Verdikte kippt, und wurde vor dem Tracker-Eingriff erhoben |
| 39 / 3 im Tracker | **gemessen** — Abfrage gegen die Datenbank nach dem Schreiben, nicht die Absicht davor |

---

## `v3.0.0` — 2026-08-11 — der Katalog steht still, sein Fingerabdruck nicht

### Was gefeuert hat

**Nichts.** Derselbe Zweck wie beim leeren Abschnitt zu `v2.2.0` weiter unten: Ein Release, das hier gar nicht auftaucht, ist von einem Release ohne §5-Prüfung nicht zu unterscheiden. Bei einem **Major** wiegt das schwerer statt leichter — die Versionsnummer ist genau das Signal, bei dem jemand annimmt, es müsse etwas fällig sein.

| Auslöser | §5-Prüfung | Ergebnis |
|---|---|---|
| **a)** Severity angehoben | `severity` über alle 120 Checks unverändert gegenüber `v2.3.0` | **feuert nicht** |
| **b)** `applies_when` nach oben erweitert | `applies_when` über alle 120 unverändert | **feuert nicht** |
| **c)** Prüfkriterium korrigiert | sieben Check-Dateien geändert, neun Stellen — **keine** davon unter `## Pass Criteria` | **feuert nicht** |
| **d)** Adoptionsstufe promoviert | `adoption` bei allen 25 Checks, die das Feld tragen, unverändert | **feuert nicht** |
| **e)** Spec-Baseline verengt | `spec_baseline` bei allen 20 Checks, die es tragen, unverändert; [§2.7](../SKILL.md#27-spec-baseline-welcher-protokollstand-gemessen-wird) nicht angefasst | **feuert nicht** |
| Der Major-Bump selbst | §5 regelt Änderungen am **Katalog**. Bewegt hat sich das Repository darum herum: vier Skills statt einem, `tools/checks/` heisst `tools/suites/`, drei Herkunftsrepos archiviert. SemVer misst die Schnittstelle, §5 misst den Massstab — zwei verschiedene Gegenstände. | **feuert nicht** |

Kein Check ist dazugekommen und keiner weggefallen: 120 vor und 120 nach dem Release. Punkt **4** der Katalog-Versionierung — «ein neuer Check ist ein neuer Vertrag» — kommt damit gar nicht erst zum Zug.

### Was sich trotzdem bewegt hat, und wovon der CHANGELOG nichts sagt

**Der Katalog-Hash.** Die sieben geänderten Dateien haben alle denselben Anlass: Die drei Companion-Skills sind in diesen Baum gezogen, also zeigen ihre Verweise nicht mehr nach `github.com/malkreide/mcp-…-skill`, sondern nach `../skills/…`. Inhaltlich ist das nichts. Für [§6.2](../SKILL.md#62-vergleich-mit-dem-vorlauf-nur-innerhalb-einer-katalog-epoche) ist es alles:

| Stand | Katalog-Hash |
|---|---|
| `v2.3.0` | `2bbded9079fd2a69…` |
| `v3.0.0` (= heutiger `main`) | `d09a60316c75040a…` |

`hash_catalog()` hasht die **Dateien**, nicht die Kriterien, und das ist Absicht: Nicht zu wissen, ob der Massstab sich bewegt hat, ist nicht dasselbe wie zu wissen, dass er gleich blieb — die sichere Richtung ist die, die keine Linie zieht. Die Folge: **Jedes Audit gegen `v3.0.0` bekommt `comparable: false` gegen jeden Vorlauf aus der `v2.3.0`-Epoche.** Der Report druckt dann keine Delta-Tabelle, sondern beide Hashes und den Grund.

Das ist **kein** Re-Audit-Auslöser. Kein Verdikt wird ungültig, kein `production_ready: true` fällt, und in die Warteschlange gehört es nicht. Es kostet aber jedem Server beim nächsten Lauf seine Trendlinie — für sieben Links. Wer den fehlenden Vergleich im nächsten Report sieht, findet die Erklärung hier, statt sie im Server zu suchen.

Und es ist **wirksam, nicht theoretisch**: `mcp-continuous-auditor` zeigt in beiden READMEs auf `mcp-audit-skill/tree/v3.0.0`, gepinnt und von `tests/test_quality_chain_table.py` festgehalten. Der neue Hash ist der, gegen den das Portfolio ab jetzt misst.

### §5e, die Serverseite — für dieses Fenster gemessen

§5e nennt neben der Katalogseite den **Server**: Wechselt einer seine `mcp_spec_version`, ist das für sich ein Auslöser, ohne dass am Katalog etwas geändert sein muss. Für das Fenster **seit dem 2026-08-08** ist die Antwort **nein**, und zwar gemessen statt angenommen — über alle 43 Repos, jedes bis vor den 2026-08-08 zurück vertieft und gegen `HEAD` gehalten.

| Frage | Ergebnis |
|---|---|
| Änderung an einer Protokoll- oder Spec-Version seit dem 2026-08-08 | **keine**, über alle 43 Repos |
| Server, die heute den neuen Stand sprechen | **2** — `amtsblatt-mcp` und `swiss-procurement-mcp`, beide `MCP_PROTOCOL_VERSION = "2026-07-28"` |
| seit wann | beide **2026-07-29**, derselbe Anlass («migrate to mcp 2.x») — also **vor** dem Fenster |

**Gesucht wurde nach dem Feld- und Konstantennamen, nicht nach dem Wert**, und das ist hier kein Detail: `2026-07-28` ist in diesem Portfolio auch ein gewöhnliches Datum. `swiss-environment-mcp` trägt `LSV_VERIFIED_ON = "2026-07-28"` — ein Probendatum, kein Protokollstand. Ein Scan über die Zeichenkette hätte den Server als migriert gemeldet, und die Zahl in der Zeile darüber wäre **3** statt 2 gewesen.

### Zwei Server stehen unter §5e, und es stand nirgends

Der `v2.0.0`-Abschnitt weiter unten führt §5e als stehenden Auslöser mit der Reichweite «**pro Server, bei seiner Migration**». Beide oben genannten sind migriert, beide am 2026-07-29 — und in dieser Datei erscheinen sie bis heute nur einmal, unter «Nicht in der Warteschlange · Audit läuft noch». Der Auslöser hat also gefeuert und wurde nie aufgeschrieben.

Die Umstände machen es nicht kleiner, sondern grösser. Beide wurden am 2026-07-29 beziehungsweise 2026-07-30 zuletzt auditiert, also **nach** ihrer Migration — aber mit `skill_version: 1.0.0`, gegen einen Katalog, der die Baseline-Achse noch gar nicht kannte. §2.7 kam erst mit `v2.0.0`. Heute teilt `v3.0.0` den Katalog so:

| `spec_baseline` | Checks | für einen `2026-07-28`-Server |
|---|---:|---|
| `2025-11-25` | 5 | messen einen Gegenstand, den sein Protokoll **nicht mehr hat** |
| `2026-07-28` | 11 | wurden bei ihm **nie gestellt** |
| `beide`, ausgeschrieben | 4 | protokollunabhängig |
| Feld fehlt → Default `beide` | 100 | protokollunabhängig |

Die fünf sind `SCALE-002`, `SCALE-003`, `SCALE-007`, `SDK-004` und `SEC-009` — dieselben fünf, die §2.7 namentlich als verengt führt.

**Und die Zahl, die das erklärt:** **Kein einziges Audit im Portfolio führt `mcp_spec_version`.** 85 Läufe in 31 von 43 Repos, keiner mit dem Feld — weder in `profile.yaml` noch in `audit-meta.json`, `summary.json` oder `verification-results.json`. Der Grund ist die Zeit und nicht die Sorgfalt: Der jüngste Lauf im **ganzen** Portfolio datiert auf den **2026-07-30**, und die höchste aufgezeichnete `skill_version` ist **1.0.0**. Pflichtfeld ist `MCP-Spec-Version` seit `v2.0.0`. Es gibt im Portfolio also kein Audit, gegen das §5e sich überhaupt prüfen liesse — die Frage «hat der Server seit seinem letzten Audit gewechselt?» hat auf keiner Seite eine aufgezeichnete Antwort.

### Was auch jetzt nicht gemessen ist

Der **Notion-Tracker**. `MCP-Spec-Version` ist dort das Pflichtfeld, und was für die beiden migrierten Server darin steht, ist von hier aus nicht zu sehen. Der Code-Pin ist ein Beleg dafür, welches Protokoll ein Server spricht, und nicht dafür, was das Profil behauptet — auseinanderlaufen können sie.

Ein Nebenbefund dazu, gemessen: `portfolio.json` im Portfolio-Repo führt `current_mcp_spec_baseline: "2025-11-25"` als **eine** Zahl fürs ganze Portfolio, `last_checked: "2026-07-28"` — einen Tag vor der Migration. Seine 44 Server-Einträge tragen **kein** eigenes `mcp_spec_version`, obwohl `required_report_metadata` im selben Dokument es als Pflichtangabe jedes Reports nennt.

### Herkunft der Zahlen

| Zahl | Herkunft |
|---|---|
| 120 Checks vor und nach dem Release | **gemessen** — `git ls-tree -r --name-only <ref> -- checks/` auf `v2.3.0` und `HEAD`, `*.md` gezählt |
| 0 Abweichungen in `id`, `title`, `category`, `severity`, `applies_when`, `adoption`, `spec_baseline` | **gemessen** — Frontmatter beider Stände geparst und Feld für Feld verglichen |
| Gegenprobe zum leeren Ergebnis | **gemessen** — derselbe Parser findet auf `HEAD` 120× `severity` und `applies_when`, 25× `adoption`, 20× `spec_baseline`. Ohne diese Zahl wäre «keine Abweichung» von «kein Feld gelesen» nicht zu unterscheiden — der Fehler, den `OPS-010` an Tests misst |
| sieben Dateien, neun Stellen, keine unter Pass Criteria | **gemessen** — `git diff --name-status -M v2.3.0..HEAD -- checks/`, dann je Hunk die nächste Überschrift darüber: siebenmal `## References`, einmal `## Description` (`OPS-010`), einmal `### Modus 3` (`SEC-028`) |
| beide Katalog-Hashes | **gemessen** — `tools/audit_init.py::hash_catalog()` gegen die aus beiden Ständen ausgecheckten `checks/`-Bäume. `MANIFEST.txt` geht in beide Hashes ein und ist in beiden identisch, trägt zur Differenz also nichts bei |
| Pin des Auditors auf `v3.0.0` | **gemessen** — `mcp-continuous-auditor` bei `9749234`, vier Verweise je README |
| «kein Auslöser greift» | **unabhängig bestätigt** — der CHANGELOG-Eintrag zu `v3.0.0` sagt dasselbe. Die Zahlen oben sind daneben erhoben und nicht daraus abgeschrieben |
| 43 Repos, keine Spec-Änderung seit dem 2026-08-08 | **gemessen** — alle nicht-archivierten `*-mcp`-Repos unter `malkreide` flach geklont und bis vor den 2026-08-08 vertieft, dann `git diff <letzte Revision vor dem Stichtag>..HEAD` über `src/`, `pyproject.toml`, `README.md`, gefiltert auf die Feld- und Konstantennamen. Ein Treffer, und der ist ein README-Absatz in `swiss-cultural-heritage-mcp`, der ausdrücklich festhält, dass der Server die Aushandlung **nicht** übersteuert |
| 2 Server auf `2026-07-28` | **gemessen** — Konstanten-Scan über alle `*/src/`, jeder Treffer einzeln am Quelltext nachgelesen. Der dritte Treffer auf die Zeichenkette (`swiss-environment-mcp`, `LSV_VERIFIED_ON`) ist ein Probendatum und wurde deshalb **nicht** gezählt |
| Migrationsdatum 2026-07-29 | **gemessen** — `git log -S'MCP_PROTOCOL_VERSION' --all` in beiden Repos, bis zum einführenden Commit zurück (`e123539`, `4ed85f6`, beide «migrate to mcp 2.x») |
| 85 Läufe in 31 von 43 Repos, jüngster 2026-07-30 | **gemessen** — alle Verzeichnisse unter `*/audits/`, die dem Run-ID-Muster entsprechen; `skill_version` aus `audit-meta.json` |
| kein Lauf führt `mcp_spec_version` | **gemessen** — Suche nach dem **Feldnamen** (nicht dem Wert) in `profile.yaml`, `audit-meta.json`, `summary.json`, `verification-results.json` aller 85 Läufe. Die zwei Treffer auf `MCP-Spec-Version` im Portfolio sind Fliesstext in `ARCH-012`-Findings von `bakom-mcp`, kein Profilfeld |
| 5 / 11 / 4 / 100 Checks je Baseline | **gemessen** — Frontmatter aller 120 Checks auf `HEAD`; dieselbe Aufteilung steht schon seit `v2.0.0` |
| `portfolio.json`-Angaben | **gemessen** — `swiss-public-data-mcp/portfolio.json`, Stand des heutigen `HEAD` |

---

## `v2.3.0` — 2026-08-08 — `DRIFT-008`, ein Live-Test muss die Quelle erreichen

### Was gefeuert hat

| Auslöser | §5-Prüfung | Ergebnis |
|---|---|---|
| **`DRIFT-008` neu** (`high`, `advisory`) | Punkt **4** der Katalog-Versionierung, nicht Punkt 5: «Ein neuer Check ist ein neuer Vertrag. Bestehende Audits sind nicht rückwirkend ungültig.» Die vier Fälle a–d setzen sämtlich eine Änderung an einem **bestehenden** Check voraus — Severity, Reichweite, Prüfkriterium, Adoptionsstufe. Keiner trifft zu, weil es vorher nichts gab, das sich hätte ändern können. | **feuert nicht** |

Dieselbe Prüfung wie bei `SEC-028` in `v2.2.0` weiter unten, mit demselben Ergebnis. Der Abschnitt steht trotzdem hier: Ein neuer Check, der in dieser Datei gar nicht auftaucht, ist von einem ungeprüften nicht zu unterscheiden.

### Woher der Check kommt

Aus dem Ausfall darüber, aber nicht aus dem Ausfall selbst — aus der **Fehldiagnose**. Fünf Läufe lang sah ein gestubbter Namensauflöser in der eigenen Suite wie ein Zertifikatsfehler von `bista.zh.ch` aus. `DRIFT-005` fragte «läuft die Live-Suite?» und war grün; sie lief fünfmal. `OPS-010 b)` beschreibt den Mechanismus des globalen Monkeypatch, fragt aber nach Mutationsabdeckung — auch grün. Niemand fragte, **ob dabei die Quelle angesprochen wurde**.

`DRIFT-008` stellt diese Frage. Er steht ausdrücklich als eigener Check und nicht als Absatz in `OPS-010`, weil dort der Mechanismus steht und hier das Kriterium; die Abgrenzung ist im Check ausgeschrieben.

**Warum `advisory`:** neuer Check, §2.3 Schritt 1. Wie viele Portfolio-Server ihn heute erfüllen, ist **nicht gemessen** — der Scan über `autouse`-Fixtures lief bisher nur gegen die eigenen Testverzeichnisse und fand ausserhalb von `zh-education-mcp` kein Vorkommen des Musters. Das ist eine Suche nach einer Signatur, kein Durchlauf gegen das Kriterium. Bei der Promotion (§5d) ist genau diese Zahl zu erheben.

**Die Nummer 007 bleibt frei.** `DRIFT-007` wurde am 2026-08-07 zurückgezogen und ging in `FID-006` auf. Eine wiederverwendete Nummer machte den Audit-Trail mehrdeutig.

---

## `v2.3.0` — 2026-08-08 — `FID-006` übernimmt die Feldnamen, `DRIFT-007` zurückgezogen

### Was gefeuert hat

| Auslöser | §5-Prüfung | Ergebnis |
|---|---|---|
| **`DRIFT-007` zurückgezogen** | Der Check war nie in einem Release — er stand vier Tage unter `[Unreleased]`. Es existiert kein Audit, das gegen ihn gemessen hat, also auch keins, das ungültig werden könnte. Unabhängig davon nennt §5b die Gegenrichtung (Reichweite verengt) ausdrücklich als CHANGELOG-Sache und nicht als Warteschlangen-Sache. | **feuert nicht** |
| **§5c** — `FID-006` bekommt Kriterien zu Feldnamen | Der Check wies bisher einen Server als bestanden aus, der die Antwortstruktur bestätigt **und** die Schreibweise fest verdrahtet. Genau diese Kombination hat im Belegfall vier von sechs Datensätzen still ausfallen lassen. Das ist «ein Kriterium, das am Ziel vorbeiging» — §5c im Wortlaut. | **feuert — kippt kein Verdikt** |

### Warum der zweite Eintrag kein Verdikt kippt

`FID-006` ist `advisory`. Er meldet und urteilt nicht; kein `production_ready: true` stützt sich darauf, dass sein Finding folgenlos blieb — dieselbe Begründung wie bei den vierzehn Migrations-Checks in `v2.0.0` weiter unten. Was sich ändert, ist der Inhalt künftiger Findings, nicht die Gültigkeit vergangener Verdikte.

Der Eintrag steht trotzdem hier, weil §5c gefeuert hat. Ein Auslöser, der geprüft und für folgenlos befunden wurde, ist von einem nicht geprüften Auslöser nur unterscheidbar, wenn er aufgeschrieben ist — derselbe Grund, aus dem `v2.2.0` weiter unten einen Abschnitt hat, in dem nichts feuert.

**Wen es beträfe, wenn der Check enforced wäre:** jeden Server, dessen Audit `FID-006` seit `v2.1.0` (2026-08-07) als `pass` geführt hat, ohne dass die Schreibweise gegen die echte Antwort gehalten wurde. Das Fenster ist kürzer als 24 Stunden. Wie viele Audits darin liegen, ist von hier aus **nicht gemessen** — die Audit-Ergebnisse liegen in den Server-Repos und im Notion-Tracker, nicht in diesem Repo. Bei der Promotion auf `enforced` (§5d) ist genau das die Zahl, die erhoben werden muss.

### Der scharfe Durchlauf, 2026-08-07

Gemessen über alle 43 Repos, **42 anwendbar** — `swiss-public-data-mcp` hat keine `pyproject.toml` und keinen Server, das ist das Portfolio-Meta-Repo.

| Hälfte A — Struktur bestätigen | von 42 |
|---|---:|
| lesen den Wurzelpfad mindestens einmal mit stillem Default (`.get("result", {})`) | **28** |
| bestätigen den Wurzelpfad irgendwo mit einem Raise | 3 |
| tragen einen eigenen **Struktur**-Fehlertyp | **0** |
| bestätigen die gelesenen Felder auf dem ersten Eintrag | **0** |
| halten die Struktur in einem Test gegen die echte Antwort | 1 |
| **erfüllen die Hälfte vollständig** | **0** |

| Hälfte B — Feldnamen | von 42 |
|---|---:|
| verdrahten mindestens einen gemischt geschriebenen Feldnamen fest | **28** |
| lesen nur kleingeschriebene Namen — die Frage beisst heute nicht | 13 |
| normalisieren an der Parse-Grenze | **1** (`zh-education-mcp`) |
| halten Feldnamen gegen die echte Antwort | **0** |

**Das ist 0 von 42, nicht ein Rückstand.** `ARCH-014` blieb `enforced`, weil sechs benannte Server mit je derselben dreizeiligen Behebung ein bewusst akzeptierter Rückstand sind (§2.3 Schritt 3). Hier ist es das ganze Portfolio, und ein Gate, das jeden Server rot färbt, wird abgeschaltet statt befolgt — genau die Form, gegen die §2.3 existiert. `FID-006` bleibt `advisory`.

**Was der Durchlauf über das Kriterium selbst sagt.** Es ist schneidbar, und das war die offene Frage. Acht Server sprechen mit CKAN, alle prüfen das `success`-Envelope — und dann trennen sie sich in einer Zeile: `zurich-opendata-mcp` schreibt `data["result"]` und scheitert laut, die anderen sieben schreiben `data.get("result", {})` und machen aus einer Formänderung eine Leermenge. Ein Kriterium, das diese beiden nicht auseinanderhält, wäre nicht durchsetzbar. Dieses tut es.

**Zwei Funde, die nur das Lesen von Hand ergeben hat:**

- `swisstopo-mcp` liest dasselbe Feld als `identDN` **und** `IdentDN`. **Beim Nachlesen korrigiert:** Der Server fängt beide Schreibweisen bereits ab — das ist kein stiller Ausfall und nicht die BISTA-Form, sondern eine handgeschriebene Alternation je Lesestelle über vier Felder. Der Befund bleibt einer, aber ein anderer: Die Quelle hält ihre Schreibweise nicht stabil, und die Antwort darauf gehört an die Parse-Grenze statt an jede Lesestelle. Behoben am 2026-08-07.
- `swiss-courts-mcp` hat die Fehlerklasse unabhängig erkannt und benannt. `UpstreamBlockedError` fängt den Bot-Schutz von entscheidsuche.ch, der mit **HTTP 200** und einem anderen JSON antwortet; der Docstring sagt: «Ohne Erkennung läse sich das wie `total == 0` (stille Leere).» Das ist `FID-006` in eigenen Worten, geschrieben ohne den Check.

### Nachgemessen nach dem CKAN-Sweep (2026-08-07, später am Tag)

Sieben Server wurden repariert — `wsl-envidat-mcp`, `swiss-energy-mcp`, `swiss-electricity-mcp`, `swiss-democracy-mcp`, `swiss-transport-mcp`, `swiss-cultural-heritage-mcp`, `seco-labor-mcp`. Alle acht CKAN-Server bestätigen ihren Wurzelpfad jetzt.

| | Erhebung | jetzt |
|---|---:|---:|
| mit mindestens einem stillen Root-Default | 28 | **27** |
| mit eigenem **Struktur**-Fehlertyp | 0 | **7** |
| Wurzelpfad irgendwo mit einem Raise bestätigt | 3 | **10** |
| **erfüllen den Check** | 0 | **0** |

**Sieben Reparaturen, eine Zahl Bewegung — und das ist die Aussage, nicht die Enttäuschung.** Nur `swiss-democracy-mcp` hat seinen **letzten** stillen Default verloren. Die übrigen sechs bedienen weitere Quellen mit demselben Idiom: GeoAdmin `find`/`identify` in `swiss-energy-mcp`, AMSTAT-Zeilen in `seco-labor-mcp`, die Ebene unter dem bestätigten `result` in `wsl-envidat-mcp`. Eine Kohorte zu reparieren repariert **einen Pfad**, nicht **einen Server** — und die Gesamtzahl misst Server.

Der Check bleibt damit auf 0 von 42 und `advisory`. Die beiden Kriterien, die niemand erfüllt, hat der Sweep nicht angefasst: die gelesenen Felder auf dem ersten Eintrag bestätigen, und Struktur oder Feldnamen gegen eine **echte** Antwort halten.

**Das Messwerkzeug hat die Reparatur nicht gesehen.** `tools/sweeps/fid006_sweep.py` meldete nach dem Sweep unverändert 13 Repos mit einem Wurzelpfad-Guard. Ursache: Seine Taint-Analyse beginnt am Parse-Aufruf, die neuen Bestätigungen sitzen aber in Helfern, die die Antwort als *Parameter* bekommen — derselbe Helfer-Blindfleck, der in diesem Portfolio schon zweimal zugeschlagen hat. Die Zahl **10** ist von Hand ausgezählt (drei aus der Erhebung plus die sieben reparierten, jeweils Klasse **und** Aufrufstelle geprüft). Die Einschränkung steht jetzt im Kopf des Skripts.

**Und eine zweite Messfalle, dieselbe Klasse.** Die erste Nachmessung ergab unverändert 28 — weil die Reparatur ihre eigene Begründung mitbringt: Die neuen Docstrings zitieren `data.get("result", {})` wörtlich, und ein Textzähler liest das als unveränderten Befund. Erst mit entfernten Kommentaren und Docstrings kommt 27 heraus. Dieselbe Falle wie beim `OPS-009`-Zähler und beim Quelltext-Test in `swiss-transport-mcp`.

### Zweite Nachmessung, nach der Fremdquellen-Nachlese (2026-08-07)

Fünf weitere PRs: `swiss-energy-mcp` (GeoAdmin `identify`/`find`), `swiss-electricity-mcp` (LINDAS SPARQL), `swiss-cultural-heritage-mcp` (Dodis Solr) — plus die zwei Ebenen unter dem bereits bestätigten CKAN-`result` in `wsl-envidat-mcp` und `swiss-transport-mcp`. Dazu `swisstopo-mcp` mit der Schreibweisen-Normalisierung.

| | Erhebung | nach dem CKAN-Sweep | jetzt |
|---|---:|---:|---:|
| mit mindestens einem stillen Root-Default | 28 | 27 | **25** |
| mit eigenem **Struktur**-Fehlertyp | 0 | 7 | 7 |
| Wurzelpfad irgendwo mit einem Raise bestätigt | 3 | 10 | 10 |
| normalisieren an der Parse-Grenze | 1 | 1 | **2** |
| **erfüllen den Check** | 0 | 0 | **0** |

**Drei Runden, drei Server Bewegung.** `wsl-envidat-mcp` und `swiss-transport-mcp` haben ihren letzten stillen Default verloren, `swiss-democracy-mcp` schon in der Runde davor. Die anderen bedienen weitere Quellen mit demselben Idiom.

**Der Fehler wandert nach unten.** Zwei der sieben Fundstellen dieser Runde waren Reste des CKAN-Sweeps selbst: Der Fix bestätigte `result` und hörte dort auf, während die Formatierer eine Ebene tiefer weiterlasen. Wer eine Ebene schliesst, sollte die nächste mitprüfen — das ist die Lehre, die in den nächsten Durchlauf gehört.

**Und die Trefferquote des Scans ist ausdrücklich schlecht.** 17 Fundstellen wurden nachgelesen, **7** waren echte Befunde, **10** keine: ein `error`-Zweig im eigenen Aggregat (`swiss-cultural-heritage`), ein echtes Optionalfeld einer CKAN-Zeile (`swiss-electricity`), das eigene Ergebnis-Dict (`seco-labor`), eine bereits bestätigte Struktur (`swiss-energy`). Ein Default ist nur dort ein Fehler, wo die Abwesenheit ein Irrtum des Lesers ist und keine Aussage der Quelle. Ein Scan, der 10 von 17 falsch anklagt, ist als Leseliste brauchbar und als Urteil unbrauchbar.

### Der erste Server, der den Check erfüllen könnte — und warum die Zahl trotzdem 0 bleibt (2026-08-08)

`zh-education-mcp` hat mit [PR #43](https://github.com/malkreide/zh-education-mcp/pull/43) alles implementiert, was `FID-006` verlangt: `_READ_FIELDS` erklärt für jeden der sechs BISTA-Endpunkte die gelesenen Spalten, `_confirm_shape` bestätigt sie auf dem ersten Eintrag und wirft `UpstreamSchemaError` mit den **tatsächlich vorhandenen** Spalten, verdrahtet an der Abrufstelle in `_fetch_csv`. Dazu 18 Unit-Tests und 12 Live-Tests, die dieselbe Erklärung gegen die echte Antwort halten.

**Er steht trotzdem auf `todo` und nicht auf `pass`, und die Portfolio-Zahl bleibt bei 0 von 42.** Das letzte Kriterium — Struktur oder Feldnamen gegen eine **echte** Antwort halten — ist implementiert, aber nie grün gelaufen. Nach [`SKILL.md` §2.6](../SKILL.md) ist ein Live-Test, der nicht durchgelaufen ist, kein bestandener Test.

**Der Grund ist die Quelle, nicht der Server.** `www.bista.zh.ch` liefert auf allen sechs OGD-Endpunkten **HTTP 502**, während die Startseite mit 200 antwortet. Erster gemessener 502 am 2026-08-07 um 21:24 UTC, letzter am 2026-08-08 um 07:34 UTC — **gut zehn Stunden**, und zwar aus **zwei unabhängigen Netzen**: aus der Audit-Sitzung heraus (acht Messungen) und aus [Lauf 31245489543](https://github.com/malkreide/zh-education-mcp/actions/runs/31245489543) auf einem GitHub-Runner (2026-08-08, 07:08–07:13 UTC, `workflow_dispatch` auf `main`).

Der Lauf ist die Messung, auf die es hier ankommt, weil er die naheliegende Gegenerklärung ausschliesst: Die 502er der Audit-Sitzung gehen alle über denselben Proxy-Ausgang, ein Runner geht über einen anderen. Beide sehen dasselbe.

| Live-Lauf 31245489543 | |
|---|---:|
| eingesammelt (`-m live`) | 15 |
| gefallen mit `502 Bad Gateway` | 10 |
| gefallen mit `TimeoutError` | 3 |
| gefallen beim Verbindungsaufbau | 1 |
| **grün** | **1** |

**Kein einziger Fehlschlag betrifft einen Feldnamen.** Der eine grüne Test ist `test_live_the_real_host_resolves_past_the_egress_guard` — der einzige, der den Host **auflöst**, aber nicht **abruft**. DNS steht also; die Anwendung dahinter antwortet nicht. *(Der erste Eintrag schrieb hier «DNS steht, TLS steht» — der zweite Satzteil ist gestrichen, siehe den TLS-Absatz weiter unten.)*

**Der zweite Lauf, und was er umwirft (2026-08-08, 07:25–07:31 UTC).** [Lauf 31246130572](https://github.com/malkreide/zh-education-mcp/actions/runs/31246130572) hat dieselbe Bilanz — 14 gefallen, 1 grün — und eine **andere Ursache**:

| | Lauf 1 (07:08) | Lauf 2 (07:25) |
|---|---:|---:|
| `502 Bad Gateway` | 10 | **0** |
| `TimeoutError` | 3 | **13** |
| TLS-Hostname-Mismatch | 1 | 1 |

**Der Hostname-Mismatch ist reproduziert.** Zweimal, im selben Test (`test_live_bista_api_letzi`), mit demselben Wortlaut — `certificate is not valid for 'www.bista.zh.ch'`, jeweils nach vier `ConnectError`-Retries. Der erste Eintrag führte ihn als «einmal beobachtet, nicht reproduziert»; das gilt nicht mehr.

**Und die Gegenevidenz war keine.** Der erste Eintrag hielt dagegen, die Nachmessung aus der Audit-Sitzung melde `ssl_verify_result=0`, die Quelle sei also in Ordnung. Nachgesehen:

```
tls=0  ip=127.0.0.1  http=502
```

`remote_ip=127.0.0.1` — der TLS-Handschlag der Sitzung endet **am Agent-Proxy**, der mit eigener CA neu signiert. Das Zertifikat von BISTA bekommt diese Umgebung überhaupt nie zu sehen. Die Zahl sagt aus, dass der Proxy sich korrekt ausgewiesen hat, und sonst nichts. Sie hat der Runner-Beobachtung nie widersprochen — hier wurde eine Messung als Beleg für etwas gelesen, das sie nicht messen kann. Dieselbe Fehlerklasse wie der Helfer-Blindfleck und die selbstzitierenden Docstrings weiter oben, nur eine Ebene tiefer: nicht das Werkzeug hat falsch gezählt, sondern der Messpunkt lag nicht dort, wo die Frage war.

**Was der Proxy-Vorbehalt nicht trifft.** Der Ausfall selbst bleibt doppelt belegt. Über den Proxy kommt eine Antwort mit `server: Microsoft-IIS/10.0` und einem 1477 Byte grossen HTML-Körper zurück — das ist der Ursprung, der 502 sagt, keine Fehlerseite des Proxys; und Lauf 1 hat dieselben 502 ohne jeden Proxy gesehen. Nur die **TLS**-Aussage der Sitzung ist wertlos, nicht die HTTP-Aussage.

### Der dritte Lauf, mit Diagnose — das Zertifikat ist geprüft (2026-08-08, 08:17–08:23 UTC)

Der Diagnoseschritt ist gebaut ([zh-education-mcp#45](https://github.com/malkreide/zh-education-mcp/pull/45)) und lief zum ersten Mal. Er erhebt Auflösung, Zertifikat **je Adresse** mit SNI und Hostnamen-Prüfung, und den HTTP-Status je Endpunkt. Ergebnis um 08:22:48 UTC:

```
### 193.246.68.83
Hostnamen-Prüfung: BESTANDEN
subject=C = CH, ST = Zürich, L = Zürich, O = Kanton Zürich, CN = www.bista.zh.ch
issuer=C = US, O = DigiCert Inc, CN = DigiCert Global G2 TLS RSA SHA256 2020 CA1
notBefore=Jun  4 2026   notAfter=Dec 19 2026
SAN: www.bista.zh.ch, biss.bista.zh.ch, api.bista.zh.ch, bista.zh.ch, pub.bista.zh.ch

Startseite                       http=200  tls=0  ip=193.246.68.83
<alle sechs Endpunkte>           http=502  tls=0  ip=193.246.68.83
```

**Damit ist «die Quelle liefert ein falsches Zertifikat» erledigt.** Öffentliche CA, richtiger Inhaber, passender SAN, gültig. Und `ip=193.246.68.83` statt `127.0.0.1`: Der Runner spricht direkt mit dem Ursprung, der Lesehinweis über aufgebrochene Verbindungen greift hier nicht. Diese Messung sagt wirklich etwas über die Quelle — im Unterschied zu der, die sie ersetzt.

**Der Ausfall ist damit sauber am Ursprung belegt**, ohne Proxy und ohne Umweg: Startseite 200, alle sechs Endpunkte 502. Rund elf Stunden.

**Und der Mismatch zeigt jetzt auf uns.** `test_live_bista_api_letzi` scheiterte um 08:22:35–08:22:47 mit `Hostname mismatch`; das `openssl` derselben Maschine, gegen dieselbe Adresse, mit derselben SNI, lief **eine Sekunde später** und bekam das gültige Zertifikat. Dazu: drei Läufe, drei Mismatches, **immer derselbe Test, immer der letzte im Lauf**. Zu deterministisch für eine flatternde Quelle.

Eine naheliegende Erklärung ist geprüft und **verworfen**: Der Egress-Guard des Servers könnte auf eine IP pinnen und dann ohne saubere SNI verbinden. Tut er nicht — `_resolve_and_validate` löst nur zur Prüfung gegen die Blocklist auf, verbunden wird danach über den Hostnamen.

Was auffiel, war die Reihenfolge: Unmittelbar davor läuft `test_live_a_dns_hiccup_costs_an_attempt_not_the_call`, der einzige Live-Test, der `getaddrinfo` monkeypatcht. **Diese Vermutung ist inzwischen widerlegt** — siehe den nächsten Abschnitt.

### Die Ursache, gefunden (2026-08-08, 08:37–08:56 UTC)

Drei Sonden, und jede hat eine Erklärung erledigt statt eine bestätigt.

| | Aufbau | Ergebnis |
|---|---|---|
| **1** ([31248804156](https://github.com/malkreide/zh-education-mcp/actions/runs/31248804156)) | `-k test_live_bista_api_letzi`, sonst nichts | `1 failed` — **derselbe Mismatch, ohne jeden Vorgänger** |
| **2** ([31248874966](https://github.com/malkreide/zh-education-mcp/actions/runs/31248874966)) | `-k "dns_hiccup or letzi"` | `2 failed` — Vorgänger 502, `letzi` Mismatch |
| **3** ([31249419687](https://github.com/malkreide/zh-education-mcp/actions/runs/31249419687)) | derselbe Tool-Aufruf, **ohne pytest** | alle vier Zustände `TLS ok`, kein Mismatch |

Sonde 1 tötet die Reihenfolge-Vermutung: kein Vorgänger, kein DNS-Patch, trotzdem der Fehler. Sonde 3 tötet die Import-Vermutung *und* den Aufrufpfad: derselbe Aufruf, dieselbe Maschine, dieselben Importe — sauberes TLS, `truststore` in keinem Zustand geladen, gescheitert allein am 502.

Übrig blieb die Differenz zwischen einem pytest-Lauf und einem nackten Skript. Sie steht in `tests/test_server.py`:

```python
@pytest.fixture(autouse=True)
def _stub_dns(monkeypatch):
    """… damit Unit-Tests hermetisch bleiben (kein echtes DNS) …"""
    monkeypatch.setattr("zh_education_mcp.http_client.socket.getaddrinfo", fake_getaddrinfo)
```

`fake_getaddrinfo` liefert **`8.8.8.8`**. Die Fixture ist `autouse` für die ganze Datei und nimmt Live-Tests **nicht** aus — die Fixtures in `conftest.py` tun das, diese eine nicht. Der einzige Live-Test jener Datei verband sich also nach `8.8.8.8:443` und sandte SNI `www.bista.zh.ch`. Google antwortet mit einem Zertifikat für `dns.google`, mithin mit `certificate is not valid for 'www.bista.zh.ch'`.

Verschärfend, und nachgemessen: `http_client` macht `import socket`, also **ist** `http_client.socket` das Modulobjekt. Wer dessen `getaddrinfo` ersetzt, ersetzt es prozessweit — auch für anyio, über das httpx verbindet. Der Stub sieht lokal aus und ist global.

Behoben in [zh-education-mcp#48](https://github.com/malkreide/zh-education-mcp/pull/48): die fehlende Ausnahme, dieselbe vorsorglich in einer zweiten Datei, und ein Wächter in `conftest.py`, der jeden Live-Test mit gestubbtem Auflöser abbricht — in jeder Datei, nicht nur den zwei bekannten. **Das Portfolio ist geprüft:** Nur dieses Repo trägt das Muster; `swisstopo-mcp` und `swiss-environment-mcp` schalten in `autouse`-Fixtures DNS-*Pinning* ab, ein Feature-Flag, und lenken den Auflöser nicht um.

**Was das für den Katalog heisst.** An der Zahl nichts — `FID-006` bleibt 0 von 42, und der Ausfall der Quelle bleibt, was er war: 502 auf allen sechs Endpunkten bei 200 auf der Startseite, inzwischen rund zwölf Stunden. Was sich ändert, ist der Status der Nebenbeobachtung: **Der «TLS-Mismatch» war nie ein Befund über BISTA.** Er war der eigene Teststub.

Zwei Lehren, und beide gehören in den nächsten Durchlauf:

1. **Ein Befund über eine fremde Quelle braucht einen Messpunkt, der die Quelle erreicht.** Zwischen «BISTA liefert ein falsches Zertifikat» und «unser Stub lenkt auf 8.8.8.8 um» liegen fünf Läufe, ein zurückgezogener Beleg, ein Diagnoseschritt und drei Sonden — und die Frage war von Anfang an dieselbe.

2. **Ein Live-Test, der gegen einen Stub läuft, ist ein Live-Test nur dem Namen nach.** Er prüft nichts und behauptet alles. Das ist dieselbe Form wie ein leeres Suchergebnis, das wie eine Antwort aussieht — die Form, gegen die `FID-003` und `FID-006` geschrieben sind —, nur eine Ebene tiefer: nicht im Server, sondern im Werkzeug, das ihn prüft. Ein Katalog, der Live-Tests als Beleg verlangt (§2.6), muss auch verlangen, dass sie live sind.

**§5 feuert nicht.** Ein Quellenausfall ist keiner der fünf Auslöser: keine Severity, keine Reichweite, kein Prüfkriterium, keine Adoptionsstufe, keine Baseline hat sich bewegt. Kein bestandenes Audit wird dadurch ungültig. Der Eintrag steht hier aus dem Grund, aus dem weiter unten `v2.2.0` einen Abschnitt hat, in dem nichts feuert: Ein Kriterium, das erfüllt **aussieht** und dessen Beleg nie erbracht wurde, ist von einem erfüllten nur unterscheidbar, wenn der fehlende Beleg aufgeschrieben ist.

**Was der Ausfall über den Check selbst sagt, und das gehört in die Promotionsentscheidung.** Das Kriterium «gegen eine echte Antwort halten» hat eine Eigenschaft, die kein anderes Kriterium in `FID-006` hat: Es ist **nicht auf Zuruf erfüllbar**. Alle übrigen kann ein Team an einem Nachmittag herstellen; dieses hängt an der Verfügbarkeit eines Dritten. Auf `enforced` gehoben hiesse das, ein Server verliert seine Produktionsreife, weil seine Quelle ein Wochenende lang aus ist — und ein Gate, das das tut, wird abgeschaltet statt befolgt. Wer promoviert, braucht dafür eine Antwort: entweder ein Alter für den letzten grünen Lauf («jünger als N Tage») oder eine ausdrückliche Ausnahme für nachweisbare Ausfälle der Quelle. Beides ist eine Entscheidung, keine Formalie — und sie steht noch aus.

**Was den Eintrag schliesst:** ein grüner Lauf von `pytest tests/ -m live` gegen `zh-education-mcp`. Der wöchentliche Live-Workflow (`live-tests.yml`, Montag 05:23 UTC) läuft von selbst und meldet sich über ein Issue mit dem Label `upstream`; er lässt sich über **Actions → Live-Tests → Run workflow** auch von Hand starten. Dann — und erst dann — bewegt sich die Zeile «erfüllen den Check» in `checks/FID-006.md` von 0 auf 1.

### Herkunft der Zahlen

| Zahl | Herkunft |
|---|---|
| 43 Repos gescannt, 42 anwendbar | **gemessen** — alle nicht-archivierten `*-mcp`-Repos unter `malkreide`, frisch gezogen am 2026-08-07 |
| 28 / 3 / 0 / 0 / 1 (Hälfte A) und 28 / 13 / 1 / 0 (Hälfte B) | **gemessen** — AST-Lauf ab der Parse-Grenze über Funktionsgrenzen hinweg, jede Einstufung von Hand nachgelesen |
| 0 eigene Struktur-Fehlertypen | **gemessen** — die 13 `Upstream*Error`-Klassen von Hand gelesen; alle betreffen Erreichbarkeit («unreachable after all retries», «budget was gone»), keine die Form |
| 8 CSV-Server, 7 fest verdrahtet, 1 normalisiert | **bestätigt** — die aus `DRIFT-007` übernommene Zahl hält dem Durchlauf stand |
| 27 / 7 / 10 nach dem Sweep | **gemessen** — Kommentare und Docstrings entfernt, sonst zählt die Begründung der Reparatur als Befund; die 10 von Hand ausgezählt, weil das Werkzeug Bestätigungen in Helfern nicht sieht |
| 25 / 7 / 10 / 2 nach der Nachlese | **gemessen** — dasselbe Verfahren; 7 von 17 Fundstellen als echte Befunde von Hand bestätigt, 10 verworfen und je Repo im PR benannt |
| 4 von 6 Endpunkten schreiben klein, 2 gross, 2 mischen innerhalb der Kopfzeile | **übernommen** aus dem `DRIFT-007`-Text vom 2026-08-03, dort am Belegfall erhoben |
| Audits mit `FID-006: pass` im Fenster seit `v2.1.0` | **nicht gemessen** — von diesem Repo aus nicht erhebbar |
| 15 / 10 / 3 / 1 / 1 in Lauf 1 | **gemessen** — Job-Log von Lauf 31245489543, jede Zeile der `short test summary info` einzeln zugeordnet |
| 15 / 0 / 13 / 1 / 1 in Lauf 2 | **gemessen** — dasselbe Verfahren am Job-Log von Lauf 31246130572. Die Ausfallform hat gewechselt, die Bilanz nicht |
| BISTA 502 seit 2026-08-07 21:24 UTC | **gemessen** — acht `curl`-Messungen aus der Sitzung plus Lauf 1; die Startseite antwortete bei jeder Messung mit 200 |
| Ausfall aus zwei unabhängigen Netzen | **gemessen** — Sitzungs-Ausgang über den Agent-Proxy, Runner-Ausgang über GitHub; kein gemeinsamer Pfad ausser der Quelle selbst. Gilt für die **HTTP**-Aussage; die Antwort trägt `server: Microsoft-IIS/10.0`, ist also die des Ursprungs und keine Fehlerseite des Proxys |
| TLS-Hostname-Mismatch | **dreimal beobachtet** — Läufe 31245489543, 31246130572 und der Lauf vom 08:17 UTC; jedes Mal derselbe Test, jedes Mal der letzte im Lauf |
| Zertifikat der Quelle gültig | **gemessen** — Diagnoseschritt auf dem Runner, 08:22:48 UTC, `ip=193.246.68.83` (kein Zwischenstopp): DigiCert Global G2, `O = Kanton Zürich`, SAN enthält `www.bista.zh.ch`, Hostnamen-Prüfung bestanden — **eine Sekunde nach** dem Mismatch derselben Maschine |
| IP-Pinning als Ursache | **geprüft und verworfen** — `_resolve_and_validate` löst nur zur Blocklist-Prüfung auf; verbunden wird über den Hostnamen, die SNI stimmt |
| Ursache des Mismatch | **gefunden** — eine `autouse`-Fixture in `tests/test_server.py` stubbt `getaddrinfo` auf `8.8.8.8` und nimmt Live-Tests nicht aus. Nachgemessen: `http_client.socket is socket` → `True`, der Patch wirkt prozessweit, anyio sieht ihn. Behoben in `zh-education-mcp#48` |
| Reihenfolge als Ursache | **geprüft und verworfen** — Sonde 1 liess den Test allein laufen (`1 selected, 1 failed`), ohne Vorgänger und ohne DNS-Patch des Nachbartests |
| Import-Nebeneffekt als Ursache | **geprüft und verworfen** — Sonde 3 misst vier Zustände in einem Prozess: alle `TLS ok`, `truststore` in keinem geladen, derselbe Tool-Aufruf scheitert allein am 502 |
| `ssl_verify_result=0` aus der Sitzung | **untauglich, zurückgezogen** — `remote_ip=127.0.0.1`; der Handschlag endet am Agent-Proxy, der neu signiert. Diese Umgebung sieht das Zertifikat der Quelle nie. Der erste Eintrag hat die Zahl als Widerspruch zur Runner-Beobachtung gelesen; sie war nie einer |

**Drei Korrekturen am Messwerkzeug, jede hat die Zahlen bewegt** — sie stehen im Kopf von `fid006_ast.py` und gehören hierher, weil eine Zahl ohne ihre Fehlversuche nicht nachvollziehbar ist:

1. Ein Zeilen-Grep setzte ein Dutzend Repos wegen `scripts/check_version_sync.py` auf die Leseliste — ein Skript, das eine Lockfile liest, ist kein Server, der seine Quelle liest.
2. Argument-Validierung zählte als bestätigter Wurzelpfad. `if not search_term.strip(): raise` sagt nichts über die Form, die ankam.
3. Taint nur innerhalb einer Funktion sah in neunzehn Repos «kein einziger Feldzugriff». Die vorherrschende Form hier ist ein `_get_json()`-Helfer, der `resp.json()` zurückgibt, während die Aufrufer die Felder lesen — gemessen wurde der Helfer, der nichts liest.

---

## `v2.3.0` — 2026-08-08 — `ARCH-014`, Klarstellung zur Abwesenheit

### Was gefeuert hat

| Auslöser | §5-Prüfung | Ergebnis |
|---|---|---|
| **Die Abwesenheitsregel** — ein Server ohne Wiederholungspfad besteht `ARCH-014` | §5 kennt keinen Auslöser für eine **Lockerung**. Die Regel verwandelt mögliche `fail` in `pass`; sie kann kein `production_ready: true` ungültig machen, und genau das ist es, wogegen §5 schützt. | **feuert nicht** |
| **§5b/c** — Reichweite des Transport-Kriteriums präzisiert | «Transport-Retries stehen nachweislich auf null» galt bisher erkennbar für Server **mit** eigener Schleife. Es gilt jetzt ausdrücklich auch für Server **ohne** — dort kippt ein gesetzter Wert das Verdikt von `pass` auf `fail`. Das ist eine echte Verschärfung. | **feuert — trifft heute niemanden** |

### Warum der zweite Eintrag trotzdem hier steht

Gemessen am 2026-08-07 über alle 43 Portfolio-Server: **15** haben keinen Wiederholungspfad, und **keiner von ihnen** setzt Transport-Retries. Der Auslöser feuert also gegen eine leere Menge.

Das gehört hierher und nicht in die Erledigt-Ablage — derselbe Fall wie `FID-003` in `v2.1.0`. Der Unterschied zwischen «geprüft und niemand betroffen» und «nicht geprüft» ist der, den [`SKILL.md` §2.6](../SKILL.md) eine Ebene höher meint. Wer einen Server baut oder erbt, der `httpx.AsyncHTTPTransport(retries=3)` setzt und sonst nichts wiederholt, prüft `ARCH-014` in demselben Zug mit.

### Was der Durchlauf sonst geändert hat, ohne §5 zu sein

Die Zahlen im Check selbst. Die Promotion vom 2026-08-03 stützte sich auf «alle elf Server erfüllen den Check heute» — elf war eine **Stichprobe**, das Portfolio hat 43. Der Durchlauf sagt: 22 erfüllen ihn mit einer Politik, 15 haben keinen Pfad (nach der neuen Regel `pass`), und **sechs** verletzen ihn.

`amtsblatt-mcp` · `bag-health-mcp` · `openlex-mcp` · `swiss-environment-mcp` · `swiss-statistics-mcp` · `zurich-opendata-mcp`

Das ist **kein** §5-Auslöser: Kein Kriterium hat sich für diese sechs bewegt, sie waren schon vorher verletzt, und ihre Audits sind dadurch nicht ungültig geworden — sie waren nie gültig. Es ist ein offener Rückstand, kein Re-Audit. Die Adoptionsstufe bleibt `enforced` und stützt sich damit nach [§2.3](../SKILL.md#23-adoptionsstufen) Schritt 3 auf «Rückstand bewusst akzeptiert» statt auf «die betroffenen Server haben nachgezogen». Der Unterschied steht jetzt im Check; ihn nicht zu schreiben wäre der Fehler aus `OPS-004` gewesen.

### Herkunft der Zahlen

| Zahl | Herkunft |
|---|---|
| 43 Server gescannt | **gemessen** — alle nicht-archivierten `*-mcp`-Repos unter `malkreide`, flach geklont, 2026-08-07 |
| 22 / 6 / 15 | **gemessen** — mechanischer Scan über `src/`, jeder Treffer **und** jeder Nicht-Treffer von Hand am Quelltext nachgelesen |
| 0 der 15 mit Transport-Retries | **gemessen** — `grep` auf `HTTPTransport(`, `urllib3`, `Retry(`, `max_retries`; alle Treffer waren der MCP-Transport, nicht der HTTP-Transport |
| 11 Server der Promotion | **übernommen** aus dem Check-Text vom 2026-08-03, dort erhoben |

Diese Datei beantwortet eine Frage: **Welche bestandenen Audits gelten nicht mehr, und warum?**

Sie ist bewusst eine Momentaufnahme mit Datum und keine gepflegte Liste. Ein Dokument, das vorgibt, immer aktuell zu sein, ist nach dem zweiten Release falsch, ohne dass es jemand merkt. Der maschinelle Stand steht im Notion-Tracker (`Audit-Status`); hier steht die **Begründung**, die dort nicht hinpasst.

**Mehrere Releases, eine Datei.** Die Auslöser aus `v2.1.0` und `v2.0.0` stehen unverändert weiter unten — sie sind nicht dadurch erledigt, dass ein neues Release erschienen ist. Ein Server, der wegen `OBS-001` in der Warteschlange stand und seither nicht reauditiert wurde, steht jetzt wegen `OBS-001` **und** `DEP-001` darin.

---

## `v2.2.0` — 2026-08-07

### Was gefeuert hat

**Nichts.** Dieser Abschnitt steht trotzdem hier, und das ist sein ganzer Zweck: Ein Release, das in dieser Datei gar nicht auftaucht, ist von einem Release ohne §5-Prüfung nicht zu unterscheiden. Der Unterschied zwischen «geprüft und niemand betroffen» und «nicht geprüft» ist derselbe, den [`SKILL.md` §2.6](../SKILL.md) eine Ebene höher meint — und den `OPS-005` an Pipelines misst.

| Eintrag | §5-Prüfung | Ergebnis |
|---|---|---|
| `SEC-028` (`high`, `enforced`, **neu**) | Punkt **4** der Katalog-Versionierung, nicht Punkt 5: «Ein neuer Check ist ein neuer Vertrag. Bestehende Audits sind nicht rückwirkend ungültig.» Die vier Fälle a–d setzen sämtlich eine Änderung an einem **bestehenden** Check voraus — Severity (a), Reichweite (b), Prüfkriterium (c), Adoptionsstufe (d). Keiner trifft zu, weil es vorher nichts gab, das sich hätte ändern können. | feuert nicht |
| Ziel-Anker (`target_revision()`) | §5 regelt Änderungen am **Katalog**, nicht am Werkzeug. Keine Severity, keine Reichweite, kein Prüfkriterium hat sich bewegt. | feuert nicht |

### Was der Anker-Fix stattdessen bedeutet

Er trifft keine Audit-*Ergebnisse*, sondern Audit-*Anker* — und die Unterscheidung ist der Grund, warum er nicht in die Warteschlange gehört.

Ein Lauf, dessen `--target-repo` auf ein Verzeichnis **unterhalb** einer Repository-Wurzel zeigte, nennt in `audit-meta.json` eine SHA aus dem umgebenden Baum: vierzig Hexziffern, plausibel, und über ein anderes Repo. Die Befunde jenes Laufs bleiben, was sie waren; unbrauchbar ist die Angabe, *woran* sie hängen.

Nachprüfbar, ohne etwas neu zu auditieren:

```bash
git -C <target_repo> rev-parse --show-toplevel
```

Kommt ein anderer Pfad zurück als der, der als `--target-repo` übergeben wurde, ist der Anker jenes Laufs wertlos — der Report belegt dann nicht, woran er sich misst. Behebung ist ein neuer Lauf mit korrektem `--target-repo`, kein Re-Audit im Sinn von §5.

---

## `v2.1.0` — 2026-08-07

### Was gefeuert hat

| Auslöser | Was passiert ist | Reichweite |
|---|---|---|
| **§5c** — Prüfkriterium korrigiert | `DEP-001` verlangte eine Obergrenze und liess offen, **welche**. Neu wird sie gemessen: Modus 4a installiert und importiert die höchste vom Cap erlaubte Version, Modus 4b nimmt den Cap testweise weg und verlangt, dass der nächste Major hereinkommt. Ein `pass` von vorher belegt nur, dass ein Deckel dasteht. | `applies_when: always` → **alle 39 abgeschlossenen Audits** |
| **§5c** — Prüfkriterium korrigiert | `FID-003` kannte zwei Ausgänge; die Rückfrage (`resultType: "input_required"`) ist der dritte und sieht erfolgreich aus. Ein Server, der sie mit der Leermenge vermischt, hat bestanden, weil niemand danach gefragt hat. | `tools_make_external_requests == true` **und** Baseline `2026-07-28` → **noch niemand**, siehe unten |

### `FID-003` wartet, es ist nicht erledigt

Gemessen am 2026-08-07 steht **keiner** der 42 Server im Tracker auf `MCP-Spec-Version: 2026-07-28` — alle 42 auf `2025-11-25`. Der dritte Ausgang kann auf dieser Baseline nicht entstehen, also trifft der Auslöser heute niemanden.

Das ist derselbe Fall wie §5e in `v2.0.0`: ein Auslöser mit benanntem, aber noch nicht eingetretenem Ereignis. Er gehört hierher und **nicht** in die Erledigt-Ablage — der Unterschied zwischen «geprüft und niemand betroffen» und «nicht geprüft» ist genau der, den `SKILL.md` §2.6 eine Ebene höher meint. Wer einen Server auf `2026-07-28` migriert, prüft `FID-003` in demselben Zug mit; die Migration ist ohnehin schon ein §5e-Anlass.

### Der Sweep vom 2026-08-02 hat es nicht vorweggenommen

Naheliegender Einwand: Am 2026-08-02 lief ein Portfolio-Sweep gegen `DEP-001` — 28 Befunde über 24 Server, gedeckelte Abhängigkeiten 61 → 89, alle behoben. Ist damit nicht ohnehin alles frisch?

Nein, und der Grund ist der Kern dieses Auslösers: Der Sweep lief gegen das **alte** Kriterium — *ein Deckel ist da*. Genau die beiden Fragen, die dieses Release ergänzt, hat er nicht gestellt. Ein Repo, das im Sweep sauber wurde, hat einen Deckel, dessen Grenze ungemessen und dessen Wirkung ungeprüft ist. Der Sweep verkleinert die Warteschlange nicht; er hat die Vorbedingung geschaffen, gegen die jetzt gemessen werden kann.

### Reihenfolge

Anders als bei `v2.0.0` gibt es hier keine Stufen: `DEP-001` gilt `always` und trifft alle 39 gleich. Massgeblich ist deshalb der ohnehin nächste Anlass je Server — Refactoring, Migrationswelle, geplantes Re-Audit. §5 verlangt ausdrücklich **kein** automatisches Reaudit aller Server.

Wer nur einen Punkt herausgreifen will: **Modus 4b zuerst.** Ein Deckel ohne Wirkung ist im Diff von einem wirksamen nicht zu unterscheiden, und der Gegenversuch kostet einen Auflösungslauf ohne Cap.

### Nicht in der Warteschlange

| Server | Status | Grund |
|---|---|---|
| `amtsblatt-mcp`, `swiss-procurement-mcp` | Findings dokumentiert | Audit läuft; die verschärften Kriterien greifen im laufenden Verfahren, nicht rückwirkend. |
| `i14y-mcp` | Triagiert | Noch nie auditiert — es gibt kein Ergebnis, das ungültig werden könnte. |

### Herkunft der Zahlen

| Zahl | Herkunft |
|---|---|
| 42 Server im Tracker | **gemessen** — `GROUP BY "Audit-Status", "MCP-Spec-Version"` gegen den Notion-Tracker, 2026-08-07 |
| 39 abgeschlossene Audits | **gemessen** — dieselbe Abfrage: 39 × `Abgeschlossen`, 2 × `Findings dokumentiert`, 1 × `Triagiert` |
| 0 Server auf `2026-07-28` | **gemessen** — dieselbe Abfrage; alle 42 auf `2025-11-25` |
| `DEP-001` trifft alle | **abgeleitet** — `applies_when: always` im Katalog |
| `FID-003` trifft heute niemanden | **abgeleitet** aus der gemessenen Baseline-Verteilung plus der Bedingung im Kriterium |
| 28 Befunde / 24 Server / 61 → 89 | **übernommen** aus dem CHANGELOG-Eintrag zum Sweep vom 2026-08-02, dort gemessen |

---

## `v2.0.0` — 2026-08-04

*Weiterhin gültig, soweit die genannten Server seither nicht reauditiert wurden.*

## Warum überhaupt

§5 nennt fünf Auslöser, unter denen ein bestehendes Audit-Ergebnis nicht mehr gilt. Mit `v2.0.0` haben zwei davon gefeuert, und ein dritter wird beim Abschluss der Migrationswellen feuern.

| Auslöser | Was passiert ist | Reichweite |
|---|---|---|
| **§5c** — Prüfkriterium korrigiert | `OBS-001` führte «Schema-Mismatch» als Protocol Error. SEP-1303 verlangt seit `2025-11-25` das Gegenteil. | `applies_when: always` → **alle 42 Server** |
| **§5c** — Prüfkriterium korrigiert | `SEC-003` kannte den `.well-known`-Discovery-Weg nach RFC 9728 nicht (SEP-985). | `auth_model != "none"` → **4 Server** (`API-Key`), plus 1 mit ungesetztem Feld |
| **§5d** — Adoptionsstufe promoviert | Die vierzehn Migrations-Checks sind heute `advisory` und blockieren nicht. | **noch nicht gefeuert** — feuert beim Abschluss von Welle D |
| **§5e** — Baseline gewechselt | Ein Server, der auf `2026-07-28` migriert, wird gegen eine teilweise andere Katalogmenge gemessen. | **pro Server, bei seiner Migration** |

Dazu, ohne eigenen §5-Auslöser zu sein: **Der `catalog_hash` hat sich bewegt.** Jeder Trendvergleich gegen einen Vorlauf vor `v2.0.0` ist nach §6.2 nicht mehr vergleichbar. `aggregate_results.py` meldet das von selbst — der Report druckt dann die beiden Epochen und keinen Pfeil.

### Was **nicht** in dieser Liste steht, und warum

Die vierzehn neuen Checks für `2026-07-28` lösen **kein** §5b aus. §5b greift, wenn ein blockierender Check Server erreicht, die vorher nicht dagegen gemessen wurden — die vierzehn sind `advisory` und blockieren nichts. Sie erzeugen Findings, die gezählt und im Report genannt werden, aber kein Verdikt kippen. Erst ihre Promotion ist ein Auslöser, und die ist §5d.

Der Unterschied ist nicht formal: Würde man sie hier aufführen, stünden 42 Server unter einem Auslöser, den es nicht gibt, und die beiden echten Gründe gingen darin unter.

---

## Reihenfolge

Alle 42 stehen unter §5c, also entscheidet nicht das *Ob*, sondern das *Wann*. Drei Stufen, absteigend nach dem, was ein falsches `pass` gekostet haben kann:

### Stufe 1 — `OBS-001` **und** `SEC-003` betroffen (4 Server)

Server mit `auth_model: API-Key`. Beide Korrekturen greifen; `SEC-003` betrifft die Auffindbarkeit des Autorisierungsservers.

Aus dem Tracker zu ziehen:

```
Auth-Modell = API-Key
```

### Stufe 2 — Audit gegen einen überholten Katalogstand (2 Server)

| Server | Warum |
|---|---|
| `lindas-mcp` | Lauf vom 2026-07-26 mit Skill `1.0.0` gegen **68** Checks. Die Kategorien `FID`, `IDENT`, `DRIFT`, `DEP` gab es damals nicht — 30 Prüfdimensionen wurden nie gestellt. |
| `swiss-housing-mcp` | Derselbe Katalogstand, und der Report nennt **weder Audit-Datum noch Catalog-Version**. Ohne `catalog_hash` ist nicht feststellbar, wogegen gemessen wurde; nach §«Woran ein Lauf hängt» ist das kein verwertbarer Audit-Trail. Ausserdem 21 von 32 Checks `partial` bei `production_ready: YES`. |

Beide standen bis zum 2026-08-04 **gar nicht im Tracker**, obwohl sie im Index (`portfolio.json`, `scope: core`, `audit: published`) geführt sind. Das ist die Lücke, für die `--verify-inventory` gebaut wurde, eine Ebene höher: Das Gate prüft Server gegen `portfolio.yaml`, aber niemand prüfte `portfolio.yaml` gegen den Index.

### Stufe 3 — der Rest (36 Server)

`OBS-001` allein. Beim nächsten ohnehin anstehenden Anlass mitnehmen — Refactoring, Migrationswelle, geplantes Re-Audit. §5 verlangt ausdrücklich **kein** automatisches Reaudit aller Server.

### Nicht in der Warteschlange

| Server | Status | Grund |
|---|---|---|
| `i14y-mcp` | Triagiert | Noch nie auditiert — es gibt kein Ergebnis, das ungültig werden könnte. |
| `amtsblatt-mcp`, `swiss-procurement-mcp` | Findings dokumentiert | Audit läuft noch; die Korrekturen greifen im laufenden Verfahren. |
| `swiss-geodata-mcp` | archiviert | Unberührt. |
| `MCP-Server-for-patent-research-` | legacy, archiviert | Unberührt. |

---

## Was beim Re-Audit anders ist als beim letzten Mal

1. **`mcp_spec_version` ist Pflicht.** Ohne das Feld stoppt `validate_profile.py` vor Schritt 2. Für nicht migrierte Server ist der Wert `2025-11-25`.
2. **Der Applicability-Report nennt Baseline-Ausfälle namentlich.** Bei einem `2025-11-25`-Profil fallen 11 Checks als `baseline-mismatch` weg — das ist erwartet und kein Fehler.
3. **Der Vergleich mit dem Vorlauf ist abgeschnitten.** Andere Katalog-Epoche; `aggregate_results.py` sagt es im Report.
4. **Die vierzehn Migrations-Checks laufen mit und blockieren nicht.** Ihre Findings erscheinen unter `advisory_findings` — namentlich, auch bei grünem Verdikt. Wer später promoviert, weiss vorher, was rot würde.

---

## Herkunft der Zahlen

Nach `SKILL.md` §4.1 — eine abgeleitete Zahl speist kein Gate:

| Zahl | Herkunft |
|---|---|
| 42 Server im Tracker | **gemessen** — `SELECT COUNT(*)` gegen den Notion-Tracker, 2026-08-04 |
| 4 mit `auth_model: API-Key` | **gemessen** — `GROUP BY "Auth-Modell"`; dazu 37 × `none`, 1 × ungesetzt |
| `OBS-001` trifft alle | **abgeleitet** — `applies_when: always` im Katalog |
| `SEC-003` trifft 4 (+1) | **abgeleitet** — `applies_when: auth_model != "none"`; der ungesetzte Eintrag ist unentschieden, nicht ausgeschlossen |
| Katalogstand der zwei Stufe-2-Audits | **gemessen** — `audit-meta.json` bzw. Report-Kopf im jeweiligen Repo |

Der eine Server mit ungesetztem `Auth-Modell` steht bewusst als «+1» und nicht in der 4: Ein leeres Feld ist keine Antwort, und ihn stillschweigend zu `none` zu zählen wäre genau der Fehler, den `SEC-003` gerade wegen einer unvollständigen Prüfung bekommen hat.
