---
id: IDENT-003
title: "Werte, die die Pipeline überschreibt, brauchen einen eigenen Check"
category: IDENT
severity: medium
applies_when: 'always'
pdf_ref: "Custom (Portfolio-Sweep 2026-07-29, 30 Server)"
evidence_required: 2
---

# IDENT-003 — Pipeline-überschriebene Werte prüfen

## Description

`server.json` ist das Manifest für die MCP Registry. Beim Veröffentlichen synchronisiert `publish.yml` die Version daraus **aus dem Tag-Namen** — die committete Fassung erreicht das publizierte Artefakt also nie.

Genau deshalb kann sie beliebig lange falsch sein. Bei `swiss-environment-mcp` stand sie von v0.2.3 bis v0.5.0 auf einer veralteten Nummer: funktional folgenlos, denn in der Registry landete jedes Mal korrekt die Tag-Version. Aufgefallen ist es niemandem, weil nichts brach.

Der Sweep fand vier Server mit dieser Abweichung (`news-monitor`, `swiss-courts`, `swiss-cultural-heritage`, `swiss-statistics` — letzterer 0.3.0 bei Paketversion 0.6.0).

**Der verallgemeinerbare Kern — und der eigentliche Grund für diesen Check:**

> Ein Wert, den die Pipeline zur Laufzeit überschreibt, wird nie geprüft. Er kann beliebig lange falsch sein, ohne dass etwas bricht.

Das gilt über `server.json` hinaus: überall dort, wo CI/CD einen committeten Wert ersetzt (Image-Tags, Chart-Versionen, generierte Manifeste, `.env.example`-Defaults), fehlt der Rückkanal. Der committete Wert wirkt dann nur noch auf **Menschen**, die ihn lesen — und führt sie in die Irre, ohne dass eine Maschine widerspricht.

## Verification

### Modus 1: code_review

Das Werkzeug dafür bringt das Repo meist selbst mit: `scripts/check_version_sync.py` aus der Remediation unten, im Portfolio-Checkout vom 2026-11-22 in 42 von 45 Repos. Vorher lesen, ob es jeden Package-Eintrag vergleicht und nicht nur den ersten. Es läuft ohne Argumente und Netz und schreibt nichts:

```bash
# Alle Versionsfelder im Manifest gegen pyproject.toml, mit dem Werkzeug des Repos
python scripts/check_version_sync.py; echo "exit=$?"

# Ohne das Skript: die Werte nebeneinander, von Hand vergleichen. Jeder
# Package-Eintrag braucht eine eigene "version"-Zeile; die Zahl der Einträge
# zeigt die dritte Suche.
grep -m1 -E '^version\s*=' pyproject.toml
grep -nE '"version"\s*:' server.json
grep -cE '"identifier"\s*:' server.json
```

Beide Ebenen prüfen: das Server-Objekt **und** jeden Package-Eintrag. Ein Bump nur an einer der beiden Stellen bleibt sonst unentdeckt — im Sweep der ursprüngliche Auslöser für den Check. Hier stand bis 2026-11-28 ein `python - <<'EOF'`-Block. Den verbietet `SKILL.md` 0.3, und er leistete nichts, was das Werkzeug des Repos nicht schon leistet.

### Modus 2: Inventar der überschriebenen Werte

Über das Manifest hinaus: Welche Werte ersetzt die Pipeline?

```bash
grep -rnE "sed -i|jq '\.|jq .*--arg|yq -i|::set-output|GITHUB_REF_NAME" .github/workflows/
```

`jq .*--arg` steht dabei, weil das Portfolio seine Version so setzt: `jq --arg v "$VERSION" '.version = $v | …'`. Das frühere Muster kannte nur `jq '.`, also ein `jq`, dem der Filter direkt folgt, und übersah den Sync-Schritt in 41 Repos, darunter `publish.yml` in `amtsblatt-mcp` (Stand 9fe4a6d, Zeile 93). Im Portfolio-Checkout vom 2026-11-22 sind es mit dem neuen Muster 103 Treffer statt 62.

Jeder Treffer bezeichnet einen Wert, der im Repo steht, aber im Artefakt anders lautet. Für jeden davon gilt die Frage: Prüft irgendetwas die committete Fassung?

### Modus 3: runtime_test — das Ergebnis der Überschreibung zurücklesen

Die Modi 1 und 2 prüfen die **Eingangsseite**: den committeten Wert und die Stelle, an der die Pipeline ihn ersetzt. Was dabei herauskommt, kommt in beiden nicht vor — und damit trifft die These dieses Checks ihn selbst:

> Ein Wert, den die Pipeline zur Laufzeit überschreibt, wird nie geprüft.

Der committete Wert ist geprüft. Der geschriebene nicht. Zwei Wege, das zu schliessen:

**a) Die beiden publizierten Seiten gegeneinander.** Registry-Manifest und Paket-Index tragen dieselbe Version, weil dieselbe Pipeline sie aus demselben Tag ableitet. Weichen sie ab, hat genau ein Schritt nicht gegriffen. Die Index-Seite liefert `shipped_probe.py` (siehe `IDENT-006`), die Registry-Seite die Oberfläche, unter der der Server dort geführt wird.

**b) Die Transformation selbst nachvollziehen.** Das `jq`/`sed`-Kommando aus dem Workflow lokal gegen einen Tag-Namen laufen lassen und das Ergebnis ansehen — nicht den Workflow lesen, sondern ausführen. Hier zeigt sich, ob es **jedes** Vorkommen erfasst:

```bash
# Die Transformation aus publish.yml, mit einem Tag durchgespielt. Den jq-Filter
# wörtlich aus dem Workflow übernehmen; hier steht die Form, die jeden Eintrag setzt.
# Ein zweiter Package-Eintrag macht sichtbar, ob der Filter ihn erfasst.
VERSION=1.2.3
jq '.packages += [.packages[0]]' server.json |
  jq --arg v "$VERSION" '.version = $v | .packages[].version = $v' |
  grep -nE '"version"\s*:'
```

Jede ausgegebene Zeile muss `1.2.3` tragen. Mit `.packages[0].version` an derselben Stelle behält die letzte Zeile die alte Version.

**Das ist keine erfundene Sorge.** Die Form `.packages[0].version` stand so in den Publish-Workflows des Portfolios, im Checkout vom 2026-11-22 in 41 Repos. Sie schreibt `.version` und `.packages[0].version`, also **nur den ersten** Package-Eintrag. In `amtsblatt-mcp` ist sie mit [#102](https://github.com/malkreide/amtsblatt-mcp/pull/102) als Fehler behoben und durch `.packages[].version` ersetzt. Kriterium 2 dieses Checks verlangt für die committete Fassung ausdrücklich «**jeder** `packages[*]`». Die Pipeline, die diese Fassung ersetzt, erfüllt das nicht. Bei einem Server mit zwei Einträgen wäre der zweite im *publizierten* Manifest desynchronisiert — und kein Kriterium dieses Checks hätte es je gesehen, weil alle nur die Datei im Repo ansehen. Solange ein Server genau einen Eintrag führt, ist es folgenlos; das ist ein Zustand, keine Eigenschaft.

Ist die publizierte Seite nicht erreichbar, ist das Ergebnis `todo`, nicht `pass` — ein Vergleich, der nicht stattgefunden hat, ist keine Bestätigung (`OPS-005`).

## Pass Criteria

- [ ] `server.json -> version` stimmt mit `pyproject.toml` überein
- [ ] **Jeder** `packages[*].version` stimmt überein, nicht nur der erste
- [ ] Ein CI-Check erzwingt das, nicht nur eine Konvention
- [ ] Der Check läuft ohne Projekt-Installation (schlanker Lint-Job genügt)
- [ ] Die Werte, die `publish.yml` zur Laufzeit überschreibt, sind dokumentiert
- [ ] Für jeden überschriebenen Wert existiert ein Check auf die committete Fassung
- [ ] **Und einer auf die geschriebene**: Der publizierte Wert wurde zurückgelesen — Registry gegen Index, oder die Transformation nachvollzogen (Modus 3)
- [ ] Die Transformation erfasst **jedes** Vorkommen des Wertes, nicht nur das erste (`packages[0]` ist kein `packages[*]`)
- [ ] Die Ableitung des Wertes ist gegen Nicht-Tag-Läufe abgesichert: Bei `workflow_dispatch` aus einem Branch ist `GITHUB_REF_NAME` der Branch-Name, und ein blindes `${VAR#v}` schreibt `main` als Version

## Common Failures

| Anti-Pattern | Risiko |
|---|---|
| «Wird beim Publish eh gesetzt» als Begründung fürs Nichtpflegen | Committete Datei führt Lesende in die Irre |
| Nur `version` geprüft, `packages[*].version` nicht | Halber Bump bleibt unentdeckt |
| Check erst im Test-Job mit voller Installation | Läuft nicht im schlanken Lint-Job, wird umgangen |
| Abbruch beim ersten Befund | Weitere, schwerere Abweichungen bleiben ungesehen (siehe IDENT-004) |
| Nur die committete Fassung geprüft | Die These des Checks, auf ihn selbst angewandt: der geschriebene Wert wird nie geprüft |
| Transformation greift auf `packages[0]` statt `packages[*]` | Im publizierten Manifest desynchron, sobald es mehr als einen Eintrag gibt — im Repo unsichtbar |
| Version aus `GITHUB_REF_NAME` ohne Tag-Prüfung abgeleitet | Ein `workflow_dispatch` aus `main` publiziert die Version `main` |
| Workflow gelesen statt ausgeführt | `jq`-Ausdrücke sind still bei Pfaden, die nicht existieren — der Fehler steht nicht im Text, sondern im Ergebnis |

## Remediation

`scripts/check_version_sync.py`, reine Standardbibliothek, im `lint`-Job:

```python
found = [("server.json -> version", server.get("version", ""))]
for i, pkg in enumerate(server.get("packages", [])):
    found.append((f"server.json -> packages[{i}].version", pkg.get("version", "")))

mismatches = [(w, v) for w, v in found if v != version]
if mismatches:
    ...
    sys.exit(1)
```

Die Bezeichnungen tragen `->` und keinen Pfeil U+2192, weil Gate-Ausgaben in cp1252 kodierbar sein müssen: Unter Windows mit umgeleiteter Ausgabe (Pipe, pre-commit, Agent) endet ein Gate sonst an seiner eigenen Erfolgsmeldung mit `UnicodeEncodeError` und Exit 1 (`OPS-005`, siebte Ausprägung).

**Einbau als Schritt in einen bestehenden Job, nicht als eigener Job.** Ein neuer Job erzeugt einen neuen Check-Namen und kann mit Branch-Rulesets kollidieren, die bestimmte Namen als erforderlich führen — im Sweep bei einem Repo real aufgetreten.

Auf Python 3.10 gibt es `tomllib` noch nicht. Wo die Matrix dort beginnt, braucht der Check einen bedingten Import mit Minimal-Parser für die zwei benötigten Felder — sonst stürzt er ab, statt zu prüfen.

## Effort

S — 30 Minuten inklusive CI-Einbau. Das Inventar der überschriebenen Werte kann länger dauern.

## References

- Portfolio-Sweep 2026-07-29: 4 von 30 Servern betroffen
- `swiss-environment-mcp` v0.5.1 — Manifest stand von v0.2.3 bis v0.5.0 falsch
- IDENT-004 — dieselbe Klasse für dokumentierte Werte
- `IDENT-006` — die Index-Seite des Vergleichs aus Modus 3; `shipped_probe.py` liest die Version aus der installierten Distribution
- `OPS-005` — nicht erreichbare publizierte Seite heisst `todo`, nicht `pass`
- OPS-001 — CI-Gates
