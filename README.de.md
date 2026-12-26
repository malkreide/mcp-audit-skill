# mcp-audit-skill

> Claude-Skill für systematische Audits von MCP-Servern gegen einen kuratierten Best-Practice-Standards-Korpus. **120 Checks**, 12 Kategorien, auf doppelter Spec-Baseline (`2025-11-25` und `2026-07-28`), mit Schweiz-Compliance-Layer für die öffentliche Verwaltung und Datentreue-Layer für Datenquellen-Server.

[![Version](https://img.shields.io/badge/version-3.4.0-blue)](./CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Checks: 120](https://img.shields.io/badge/Checks-120-blue.svg)](./checks/)
[![Coverage: A1–A9, B1–B12, C1–C4](https://img.shields.io/badge/Best--Practice%20Coverage-A1%E2%80%93A9%2C%20B1%E2%80%93B12%2C%20C1%E2%80%93C4-success)](./CHANGELOG.md)
[![MCP Spec: 2025-11-25 + 2026-07-28](https://img.shields.io/badge/MCP%20Spec-2025--11--25%20%2B%202026--07--28-orange)](https://modelcontextprotocol.io/specification/)

🇬🇧 [English Version](README.md)

---

**Was es ist:** Ein Claude-Skill, der MCP-Server systematisch gegen veröffentlichte Best Practices auditiert. Jeder Check referenziert seine Quelle, hat klare Pass-Kriterien, einen Remediation-Pfad und einen Aufwands-Indikator.

**Was es nicht ist:** Kein automatischer Code-Scanner, kein Vulnerability-Tool, kein Compliance-Stempel. Der Skill macht die Methodik reproduzierbar — Architektur-Urteile bleiben menschlich.

## Architektur-Modell

Die Checks orientieren sich am Fünf-Schichten-Sicherheitsmodell, das in der MCP-Sicherheits-Community als Konsens-Architektur etabliert ist. Jede Schicht prüft eigenständig — keine vertraut der nächsthöheren blind.

```text
┌────────────────────────────────────────────────────────┐
│  LLM-Host (Claude, ChatGPT, Cursor)                    │
│  Untrusted: kann Prompt-Injektionen enthalten          │
└────────────────────────┬───────────────────────────────┘
                         │
┌────────────────────────▼───────────────────────────────┐
│  MCP-Gateway / Policy Layer                            │
│  Rate-Limit · Audit-Log · DLP · Tool-Allowlist         │
└────────────────────────┬───────────────────────────────┘
                         │
┌────────────────────────▼───────────────────────────────┐
│  Authentifizierung & Autorisierung                     │
│  OAuth 2.1 + PKCE · Resource Indicators · Scopes       │
└────────────────────────┬───────────────────────────────┘
                         │
┌────────────────────────▼───────────────────────────────┐
│  MCP-Server-Logik                                      │
│  Input-Validierung · Schema · Idempotenz · Sandbox     │
└────────────────────────┬───────────────────────────────┘
                         │
┌────────────────────────▼───────────────────────────────┐
│  Datenquelle / Backend                                 │
│  Read-only Service-Account · Least Privilege           │
└────────────────────────────────────────────────────────┘
```

## SOLID für MCP-Server

Die fünf Prinzipien, an denen sich der gesamte Check-Katalog ausrichtet:

| Prinzip | Bedeutung | Schlüssel-Checks |
|---|---|---|
| **S**andbox | Jeder Server in Docker / WASM mit Egress-Filter | [`SEC-007`](./checks/SEC-007.md), [`SEC-021`](./checks/SEC-021.md) |
| **O**Auth 2.1 | OAuth statt API-Keys, mit PKCE und Resource Indicators | [`SEC-001`](./checks/SEC-001.md), [`SEC-002`](./checks/SEC-002.md), [`SEC-003`](./checks/SEC-003.md) |
| **L**east Privilege | Service-Account-Rechte minimal halten | [`SEC-003`](./checks/SEC-003.md), [`SEC-013`](./checks/SEC-013.md) |
| **I**dempotency | Idempotency-Keys + Compensating Actions bei jedem Write | [`ARCH-010`](./checks/ARCH-010.md) |
| **D**efense-in-Depth | Gateway + Auth + Schema + Sandbox + DLP gestapelt | [`SCALE-005`](./checks/SCALE-005.md), [`SEC-018`](./checks/SEC-018.md), [`SEC-023`](./checks/SEC-023.md) |

Wer alle fünf abdeckt, ist gegen ~80% der heute beobachteten Angriffsklassen geschützt. Die übrigen ~20% — primär Prompt-Injection auf Tool-Description-Ebene — sind strukturell ungelöst und brauchen organisatorische Kontrollen (Human-in-the-Loop, Threat Detection, Audit-Reviews).

## Anchor-Demo

> «Erfüllt mein `parlament-mcp`-Server alle 23 Security-Checks für eine Phase-1-Read-only-Anbindung an Stadt-Zürich-Verwaltungsdaten?»

Mit installiertem Slash-Command:

```
> /audit-mcp .
```

Output: Profil-getriebene Auswahl der ~30 anwendbaren Checks aus 120, automatisierte Verifikation aller `automated`/`config_check`/`documentation_check`-Modi, Findings-Stubs für `code_review`/`runtime_test`-Modi, vollständiger Audit-Report nach Template — alles in `<repo>/audits/YYYY-MM-DD-<server-name>/`.

## Standards-Provenance

Die 120 Checks stammen aus zwei kuratierten Best-Practice-Dokumenten plus fünf eigenen Layern (Schweiz-Compliance, Datentreue, Identität, Upstream-Drift, Abhängigkeitsauflösung) in auditierbarer Form. Jeder Check trägt im Frontmatter eine `pdf_ref`-Referenz auf seine Quelle.

| Quelle | Inhalt | Abgeleitete Checks |
|---|---|---|
| **Hauptkatalog** «MCP Server-Entwicklung — Best Practices & Standards» | Architektur, SDK-Patterns, Security, Skalierung, Observability, Human-in-the-Loop | 54 Checks (v0.1–v0.4) |
| **Architektur-Anhang** «Architektur und Sicherheit von MCP-Servern» | Sektion A (Architektur, A1–A9), Sektion B (Sicherheit, B1–B12), Sektion C (Operative Praxis, C1–C4); schliesst u.a. Lethal-Trifecta-, Idempotency- und Egress-Control-Lücken | 14 Checks (v0.5) |
| **Schweiz-Compliance-Layer** | revDSG, EDÖB-Meldepflicht, ISDS Stadt Zürich, OGD-Lizenz-Compliance, Volksschule-spezifische Datenschutz-Anforderungen | 8 Checks (`CH-*`) |
| **Datentreue-Layer** | Scope-Defaults, Recall gegen Ground Truth, Leermenge ≠ Abwesenheit, Query-Syntax, Antwortstruktur bestätigen bevor gezählt wird, unterdrückte Zahlwerte. Abgeleitet aus einem realen Portfolio-Vorfall ([termdat-mcp#11](https://github.com/malkreide/termdat-mcp/issues/11)) und aus einer Registry-Abfrage, die eine Ebene über den Feldern las | 7 Checks (`FID-*`) |
| **Identitäts-Layer** | User-Agent, `__version__`, Manifest-Version, dokumentierte Version — als was sich ein Server nach aussen ausgibt; dazu die Frage, ob das publizierte Artefakt überhaupt noch startet. Abgeleitet aus einem Portfolio-Sweep über 30 Server und aus zwei toten Releases auf dem Index | 7 Checks (`IDENT-*`) |
| **Upstream-Drift-Layer** | Der Vertrag mit der Quelle ändert sich, und nichts bemerkt es: abgeschaffte Endpoints, Fallbacks die den Datensatz austauschen, Assertions die auch der Fehlerfall erfüllt — dazu Prosa im Repo, die dem Code widerspricht. Abgeleitet aus einem realen Portfolio-Vorfall ([meteoswiss-mcp#33](https://github.com/malkreide/meteoswiss-mcp/issues/33), #35, #37) und aus einem CHANGELOG, das Gemergtes als ausstehend führte | 7 Checks (`DRIFT-*`) |
| **Dependency-Layer** | Eine Range ohne Obergrenze überlässt die Wahl der Major-Version dem, der als Nächstes publiziert: Das veröffentlichte Artefakt ändert sich, ohne dass jemand es publiziert. Abgeleitet daraus, dass `mcp` 2.0.0 am 2026-07-28 `mcp.server.fastmcp` entfernte und zwei Releases tötete, an denen nichts falsch war | 1 Check (`DEP-*`) |
| **Architektur** | Tool-Design, Annotations, Idempotency und Repo-Struktur aus Hauptkatalog Sec 2 und Anhang A; dazu die Retry-Politik gegenüber der Quelle (`ARCH-014`) — Eigenbefund: zum Zeitpunkt der Erhebung wiederholten von elf Portfolio-Servern acht, keiner las `Retry-After` und keiner streute seinen Backoff; heute erfüllen alle elf den Check; dazu die sieben Stateless-Checks aus der Spec-Migration; dazu die Versionsquelle (`ARCH-022`) — Eigenbefund: ein Submodul, das `__version__` aus dem Paket-Root zurückliest und allein durch die Zeilenreihenfolge in `__init__.py` zusammenhält, gemessen kalt und warm in getrennten Interpretern | 22 Checks (`ARCH-*`) |
| **Spec-Migrations-Layer** (`2026-07-28`) | Zustandslosigkeit, `server/discover`, handle-basierter Zustand, `resultType`, abgekündigte Roots/Sampling/Logging, `ttlMs`/`cacheScope`, Extensions, Pflichtheader `Mcp-Method`/`Mcp-Name`, Frist für Legacy-SSE, `subscriptions/listen`, MRTR, RFC-9207-`iss`, CIMD statt DCR, `x-mcp-header`. Jeder Check nennt seine SEP-Nummer im Frontmatter | 14 Checks über `ARCH`, `SCALE`, `HITL`, `SEC` |
| **Security** | Bedrohungsmodell, Secrets, SSRF, DNS-Pinning, Auth und die eingehende Host-Allow-List aus Hauptkatalog Sec 4 und Anhang B, dazu drei Checks aus der Spec-Migration; dazu die Fehler-Taxonomie des Egress-Guards (`SEC-028`) — Eigenbefund: ein Exception-Typ für Policy-Verstoss und transienten Auflösungsfehler, womit die Retry-Politik die beiden nicht unterscheiden kann und dem Aufrufer die falsche Ursache genannt wird (`zh-education-mcp`, 2026-08-03) | 28 Checks (`SEC-*`) |
| **Observability** | Logging, Fehler-Klassifikation, SIEM und Tracing aus Hauptkatalog Sec 6 und Anhang B10; dazu Fehler-Diagnostizierbarkeit (`OBS-007`) — Eigenbefund: ein Fehler, nach aussen korrekt maskiert, nach innen mit nichts dahinter ([swiss-efv-mcp#16](https://github.com/malkreide/swiss-efv-mcp/pull/16)); dazu der Bereitschaftsmarker (`OBS-008`) — Eigenbefund: von 42 veröffentlichten Servern sagen 15 in sechs Sekunden bei geschlossenem stdin überhaupt nichts, womit kein Werkzeug einen laufenden Server von einem beim Import gestorbenen unterscheiden kann | 8 Checks (`OBS-*`) |
| **Operative Praxis** | Test-Strategie, Doku-Standard und Phasenarchitektur aus Anhang C; dazu Audit-Redlichkeit (`OPS-004`), Pipeline-Ehrlichkeit (`OPS-005`) ausführbare Anleitungen (`OPS-007`) und überhaupt prüfbare Guards (`OPS-008`) — Eigenbefunde: ein Report, der einen unerklärten Rest mit einer Vermutung schloss ([termdat-mcp#11](https://github.com/malkreide/termdat-mcp/issues/11)), eine Testsuite, die kein Workflow ausführte ([mcp-continuous-auditor#29](https://github.com/malkreide/mcp-continuous-auditor/pull/29)), eine Setup-Anleitung, die in PowerShell ein Syntaxfehler ist, Fixtures, die nie jemand mit der Quelle verglichen hat (`OPS-009`), und eine Fake-Uhr, unter der ein Budget-Defekt durch sechs Server reiste, ohne rot zu werden (`OPS-010`) | 10 Checks (`OPS-*`) |

## Schnellstart

### Voraussetzungen — Cross-Platform

| Betriebssystem | Voraussetzung |
|---|---|
| Linux / macOS | Python 3.11+, Bash, `git`, `yq` |
| Windows (Git Bash) | Python 3.11+, `PYTHONUTF8=1` in der Audit-Sitzung, Git Bash, `git`, `yq` |

**Windows-User:** Setze `PYTHONUTF8=1` in der Shell, in der das Audit läuft, nur für diese Sitzung und nicht dauerhaft im Benutzerprofil. Die Werkzeuge des Skills und die Snippets aus den Checks erwarten UTF-8, sonst bricht Python bei Umlauten oder Emojis ab, sobald die Ausgabe umgeleitet ist:

```powershell
# PowerShell, nur diese Sitzung
$env:PYTHONUTF8 = "1"

# Git Bash, nur diese Sitzung
export PYTHONUTF8=1
```

Die Einstellung gilt für die Werkzeuge des Skills, nicht für die Gates des geprüften Repos ([`SKILL.md`](SKILL.md) 0.1). Diese Gates sind Gegenstand des Audits und laufen so, wie das Repo sie aufruft. Ein `PYTHONUTF8=1` im Benutzerprofil erreicht jeden pre-commit-Hook und jedes Gate auf dem Gerät und verdeckt genau den Fehler, den [`OPS-005`](checks/OPS-005.md) Modus 5 sucht: Ein Gate, das in seiner Erfolgsmeldung U+2192 druckt, endet mit der Einstellung mit Exit 0, ohne sie mit `UnicodeEncodeError` und Exit 1, so wie bei allen, die sie nicht gesetzt haben. Wer sie nach einer früheren Fassung dieses README dauerhaft gesetzt hat, entfernt sie: in PowerShell mit `[Environment]::SetEnvironmentVariable("PYTHONUTF8", $null, "User")`, in Git Bash die Zeile `export PYTHONUTF8=1` in `~/.bashrc`.

Pfad-Helpers für Skill-Scripts liegen unter [`tools/paths.sh`](tools/paths.sh) (Bash) und [`tools/path_utils.py`](tools/path_utils.py) (Python). Sie konvertieren zwischen `/c/Users/foo` (Git Bash) und `C:\Users\foo` (Windows-native, was die Read/Edit/Write-Tools brauchen).

### Als Claude-Code-Slash-Command (`/audit-mcp`)

Der Skill bringt einen Slash-Command mit, der den 8-Schritte-Workflow als Claude-Code-Workflow ausführt — Profil-Load, Applicability-Filter, automatisierte Check-Ausführung, Findings-Generierung und Report-Erstellung in einem Lauf.

```bash
git clone https://github.com/malkreide/mcp-audit-skill.git
cd mcp-audit-skill
./setup-slash-command.sh
```

Das Setup-Script symlinkt `.claude/commands/audit-mcp.md` nach `~/.claude/commands/`, damit `/audit-mcp` global in jeder Claude-Code-Session verfügbar ist.

Verwendung:

```bash
# In einem MCP-Server-Repo oder beliebigen Verzeichnis
claude
```

```
> /audit-mcp .
> /audit-mcp /pfad/zum/server-repo
> /audit-mcp https://github.com/malkreide/zh-education-mcp
```

Output landet in `<repo>/audits/YYYY-MM-DD-<server-name>/` mit:

- `audit-report.md` — Gesamtreport nach Template
- `findings/<check-id>-*.md` — pro Fail/Partial-Check ein Finding
- `raw/<check-id>.txt` — Roh-Output der Bash-Befehle für Audit-Trail

Automatisierungstiefe ist **Standard**: alle `automated`/`config_check`/`documentation_check`-Modi laufen automatisch, `code_review`/`runtime_test`-Modi werden als TODO mit Such-Pattern in den Report geschrieben (kein Pattern-Match-Halluzinieren).

### Portfolio-Batch-Audit (`audit-portfolio.sh`)

Wenn du mehrere MCP-Server in einem Run auditieren willst, nutze das Top-Level-Script `audit-portfolio.sh`. Es liest deine `portfolio.yaml` (Server-Liste mit Profil pro Server), klont jedes Repo, ruft `claude -p` mit dem `/audit-mcp`-Slash-Command non-interactive auf und aggregiert die Findings in eine `portfolio-summary.md`.

```bash
cp portfolio.example.yaml portfolio.yaml
$EDITOR portfolio.yaml          # deine Server-Liste anpassen
./audit-portfolio.sh --dry-run  # Plan verifizieren, kein claude-Call
./audit-portfolio.sh            # echter Run, alle Server sequenziell
./audit-portfolio.sh zh-education-mcp foo-mcp   # Subset
./audit-portfolio.sh --force    # auch heute schon auditierte Server neu
```

`portfolio.yaml` ist `.gitignore`d — committe deine Server-Liste nicht versehentlich. Dependencies: `yq` (Mike Farahs Go-yq oder kislyuks Python-yq + `jq`), `git`, `claude` CLI. Output landet in `portfolio-logs/<datum>/`.

### Notion-Sync (`audit-notion-sync.py`) — bidirektionale Tracker-Integration

Wenn dein Audit-Tracker in Notion lebt, nutze `audit-notion-sync.py` für bidirektionale Synchronisation: Pull generiert `portfolio.yaml` aus dem Tracker, Push schreibt Findings-Anzahl und Audit-Status nach jedem Lauf zurück. Stdlib-only, kein `pip install` nötig.

**Einmaliges Setup:**

1. In Notion: Tracker → `•••` → **Connections** → **+ Add connections** → deine Internal Integration auswählen
2. Im Tracker drei Properties anlegen. Jede hat einen Default, auf den der Sync zurückfällt — eine fehlende Spalte scheitert also nicht, sie entscheidet still etwas für dich:

   | Property | Type | Optionen | Was der Default kostet |
   |---|---|---|---|
   | `Org-Kontext` | Multi-select | `Stadt Zürich`, `Schulamt`, `Volksschule`, `Enterprise` | Alle Org-Flags `False` — die meisten CH-Compliance-Checks fallen weg |
   | `MCP-Spec-Version` | Select | `2025-11-25`, `2026-07-28` | Jeder Server wird gegen die `2025-11-25`-Hälfte des Katalogs geprüft |
   | `SDK-Sprache` | Select | `Python`, `TypeScript` | Jeder Server gilt als Python — `SDK-001…006` und `IDENT-005` messen das falsche SDK |

   Danach pro Server ausfüllen. Eine **leere Zelle** verhält sich genau wie eine fehlende Spalte; `pull` nennt die betroffenen Server namentlich, damit es nicht unbemerkt durchgeht.

3. Token in deine Shell-RC (niemals committen):

   ```bash
   # bash / zsh
   export NOTION_TOKEN="ntn_..."
   ```

   ```powershell
   # PowerShell — nur diese Session
   $env:NOTION_TOKEN = "ntn_..."
   # PowerShell — dauerhaft, wirkt im nächsten Terminal
   [Environment]::SetEnvironmentVariable("NOTION_TOKEN", "ntn_...", "User")
   ```

4. Verifizieren — die Ausgabe muss für alle drei Properties `present ✓` zeigen:

   ```bash
   python3 audit-notion-sync.py health
   ```

**Verwendung:**

```bash
# Nur Pull (Tracker → portfolio.yaml)
python3 audit-notion-sync.py pull --force
./audit-portfolio.sh

# Oder kombiniert: Pull, Audit, Push in einem Run
./audit-portfolio.sh --from-notion --sync-back
```

Der Pull filtert standardmässig auf Server mit `Audit-Status` ∈ {`Triagiert`, `In Audit`} — `--all` ignoriert den Filter. Der Push setzt `Findings` (number), `Audit-Status` (auf `Findings dokumentiert`) und appendet eine Notiz mit dem Report-Pfad. Formula-Felder (`Risiko-Score`, `Reife-Score`, `Prio`) bleiben unangetastet.

Die DB-ID ist als Default auf `a2736a65-677d-4cf3-9f94-e874f74a1975` (Stadt Zürich Schulamt MCP Audit Tracker) gesetzt; `NOTION_AUDIT_DB_ID` env var überschreibt.

### Kontinuierlicher Portfolio-Audit mit Änderungserkennung (GitHub Actions)

Ein Batch-Lauf auditiert jedes Mal jeden Server — auch die, an denen sich seit dem letzten Audit nichts bewegt hat. Das kostet bei jedem Lauf dasselbe und erzeugt ein neues LLM-Urteil über unveränderten Code, das ohne Grund vom letzten abweichen kann. [`tools/portfolio_changes.py`](tools/portfolio_changes.py) beantwortet vor dem Lauf, *welche* Server ein Audit brauchen, und danach, *welche* tatsächlich eines bekommen haben.

```bash
python tools/portfolio_changes.py plan --portfolio portfolio.yaml --state audit-state.json
python tools/portfolio_changes.py record --portfolio portfolio.yaml --state audit-state.json --work-dir ~/mcp-audit-runs --since 2026-12-26T02:17:00+00:00 zh-education-mcp
```

Fällig ist ein Server, wenn sein Default-Branch einen neuen `HEAD` hat, der Katalog gewechselt hat (§5), seine `mcp_spec_version` gewechselt hat (§5e), ein anderes Profilfeld gewechselt hat oder sein letztes Audit älter ist als `--max-age-days` (Default 90 — `DRIFT-*` und `FID-*` messen die Quelle, und die bewegt sich ohne Commit). `--max-audits` deckelt einen Lauf; was darüber hinaus fällig ist, steht als `deferred` im Plan und beim nächsten Mal vorn, ältestes Audit zuerst. Ein Repo, das `git ls-remote` nicht erreicht, ist `unreachable` und Exit 1 — nie «aktuell». `record` übernimmt einen Server erst in den Zustand, wenn ein nicht-leerer Report aus *diesem* Lauf vorliegt, und nimmt SHA und Katalog-Hash aus dessen `audit-meta.json`: was gemessen wurde, nicht was geplant war.

[`examples/portfolio-audit.workflow.yml`](examples/portfolio-audit.workflow.yml) verdrahtet das zu einem wöchentlichen GitHub-Actions-Lauf: planen, nur die fälligen Server auditieren, verzeichnen, `audit-state.json` committen, optional nach Notion zurückschreiben. Die Datei gehört in ein **privates** Ops-Repo (Inventar und Roh-Output), pinnt den Katalog über die Variable `MCP_AUDIT_SKILL_REF` auf einen Tag und läuft ohne sie nicht, und hält `NOTION_TOKEN` aus dem Schritt heraus, der den Agenten fährt. Die Einrichtung steht im Kopf der Datei.

### Als hochladbarer Skill (`mcp-audit.skill`)

Für Claude Desktop und claude.ai, wo es kein Repository gibt, in das man klonen könnte. Eine Datei, einmal hochgeladen, in jeder Konversation verfügbar.

1. **Herunterladen:** [`mcp-audit.skill`](https://github.com/malkreide/mcp-audit-skill/releases/latest/download/mcp-audit.skill) aus dem letzten Release — oder [die Kopie in diesem Repository](./mcp-audit.skill), die die CI mit den Quellen deckungsgleich hält.
2. **Hochladen** in Claude: Einstellungen → Capabilities → Skills → **Upload skill** → `mcp-audit.skill` auswählen.
3. **Benutzen:** `Auditiere <server-name> gegen den mcp-audit-Katalog`. Der Skill löst über seine eigene Beschreibung aus; ihn zu nennen ist nicht nötig.

Das Paket ist ein *Teilbaum* dieses Repositories, kein umgebautes: `SKILL.md`, alle 120 Checks, die Templates, die Referenz-Dokumente und die Werkzeuge unter `tools/` — jedes an demselben relativen Pfad wie hier. Das ist Absicht: `SKILL.md` nennt seine Dateien repo-relativ (`python "$SKILL_BASE/tools/audit_init.py"`), damit im installierten Skill wörtlich derselbe Aufruf läuft wie im Klon. Nicht im Paket ist die CI-Maschinerie dieses Repositories (`tools/harness/`, `tools/suites/`, `scripts/`, die Workflows) — sie hätte in einem Skill keinen Gegenstand.

Selbst bauen statt herunterladen:

```bash
python tools/build_skill.py     # → ./mcp-audit.skill
```

Der Build ist bit-identisch reproduzierbar, und [`skill-manifest.txt`](./skill-manifest.txt) ist die einzige Quelle der Wahrheit für den Inhalt. `audit/5` in der Harness hält das eingecheckte Archiv bei jedem Push gegen die Quellen — ein Katalog, der wächst, während das Archiv stehen bleibt, ist genau die stille Unvollständigkeit, um die es in `OPS-004` geht.

### Als Claude-Code-Skill (Klon)

```bash
git clone https://github.com/malkreide/mcp-audit-skill.git ~/skills/mcp-audit
```

Dann in Claude: `Verwende mcp-audit-Skill für <server-name>`. Der Workflow läuft interaktiv ohne Slash-Command-Automatisierung.

## Check-Katalog im Überblick

| Code | Bereich | Quelle | Anzahl | Severity-Profil |
|---|---|---|---:|---|
| `ARCH` | Tool-Design, Annotations, Idempotency, Retry-Politik, Repo-Struktur, Versionsquelle, Spec-Versionierung, Stateless-Konformität, Handles, Extensions | Hauptkatalog Sec 2 + Anhang A + Custom + Spec 2026-07-28 | 22 | 2 critical · 8 high · 12 medium |
| `SDK` | FastMCP, TypeScript, Zod, Lifecycle | Hauptkatalog Sec 3 | 6 | — · 4 high · 2 medium |
| `SEC` | Security (grösste Kategorie) | Hauptkatalog Sec 4 + Anhang B + Spec 2026-07-28 | 28 | 8 critical · 17 high · 3 medium |
| `SCALE` | Transport, Load Balancing, Container, Gateway, Pflichtheader, Abkündigungsfristen | Hauptkatalog Sec 5 + Spec 2026-07-28 | 10 | — · 5 high · 5 medium |
| `OBS` | Logging, Errors, SIEM, OpenTelemetry, Bereitschaftsmarker | Hauptkatalog Sec 6 + Anhang B10 + Custom | 8 | 1 critical · 2 high · 5 medium |
| `HITL` | Sampling, Human-in-the-Loop, Multi Round-Trip Requests | Hauptkatalog Sec 7 + Spec 2026-07-28 | 6 | 2 critical · 3 high · 1 medium |
| `CH` | DSG/EDÖB, ISDS Stadt Zürich, Volksschule | Custom | 8 | 2 critical · 4 high · 2 medium |
| `OPS` | Test-Strategie, Doku-Standard, Phasenarchitektur, Audit-Redlichkeit, Pipeline-Ehrlichkeit, reproduzierbare Urteile, ausführbare Anleitungen, prüfbare Guards, Herkunft der Fixtures, Gegenprobe als Abnahmekriterium | Anhang C + Custom | 10 | — · 7 high · 3 medium |
| `FID` | Datentreue: Scope-Defaults, Recall, Leermengen, Query-Syntax, Antwortstruktur, unterdrückte Zahlwerte | Custom | 7 | 1 critical · 4 high · 2 medium |
| `IDENT` | Identität: User-Agent, `__version__`, Manifest, Doku-Version, Release-Gap, Gesundheit des Artefakts | Custom | 7 | — · 3 high · 3 medium · 1 low |
| `DRIFT` | Upstream-Vertrag und Repo-Prosa: Endpoint-Drift, Fallback-Semantik, Testgüte, CHANGELOG gegen Code | Custom | 7 | — · 4 high · 3 medium |
| `DEP` | Auflösungsraum des publizierten Artefakts: Obergrenzen, Major-Wechsel | Custom | 1 | — · 1 high |
| **Total** | | | **120** | **16 critical · 62 high · 41 medium · 1 low** |

## Severity-Stufen

| Stufe | Bedeutung | Konsequenz |
|---|---|---|
| `critical` | Sicherheitslücke / Compliance-Bruch | Blockiert Produktion |
| `high` | Architektureller Mangel mit signifikantem Risiko | Im laufenden Sprint fixen |
| `medium` | Best-Practice-Verletzung | Im nächsten Sprint planen |
| `low` | Polish, Optimierung | Backlog |

## Adoptionsstufen

Severity sagt, **wie schlimm** ein Verstoss ist. Die Adoptionsstufe sagt, **ob der Katalog das Portfolio schon darauf festnageln darf**. Ohne die zweite Achse trifft jeder neue Check am Tag des Merges 30+ Server als rote Pipeline — so werden Checks zurückgenommen statt übernommen.

| Stufe | Bedeutung | Konsequenz |
|---|---|---|
| `enforced` | Der Katalog hält das Portfolio daran fest | Ein `fail` auf `critical`/`high` blockiert Production-Readiness |
| `advisory` | Der Check meldet, urteilt aber noch nicht | Finding wird erzeugt, gezählt und mit voller Severity geführt — blockiert aber nicht |

Das Feld ist optional; fehlt es, gilt `enforced`. Von 120 Checks sind genau fünfundzwanzig `advisory`: `ARCH-022`, `FID-006`, `FID-007`, `OBS-008`, `OPS-005`, `OPS-006`, `OPS-007`, `OPS-008`, `OPS-009`, `OPS-010`, `DRIFT-008` — dazu die vierzehn Migrations-Checks `ARCH-015`, `ARCH-016`, `ARCH-017`, `ARCH-018`, `ARCH-019`, `ARCH-020`, `ARCH-021`, `HITL-006`, `SCALE-008`, `SCALE-009`, `SCALE-010`, `SEC-025`, `SEC-026` und `SEC-027`. `DEP-001`, `DRIFT-006`, `OBS-007` und `ARCH-014` gingen denselben Weg und sind inzwischen auf `enforced` promoviert — die Brücke soll eine Handvoll neuer Checks tragen, nicht volllaufen.

**Fünfundzwanzig sind nicht fünfundzwanzig gewöhnliche Checks auf der Brücke.** Vierzehn davon sind die Migrations-Kohorte, die geschlossen abgeht; elf sind gewöhnlich, und vier Checks sind bereits auf `enforced` hinübergegangen. Das ist der Mechanismus bei der Arbeit, nicht die volllaufende Brücke — und der Wächter misst es genauso: Die Quote in `tests/test_adoption_stage.py` zählt den Rest ohne die Kohorte.

Die vierzehn kamen gemeinsam auf die Brücke, weil sie ein Protokoll messen, auf das das Portfolio noch nicht migriert ist: Die Wellen A–D laufen erst an. Die Verteilung je Server steht in `portfolio.json` (`mcp_spec_version`, `migration_wave`), nicht hier — diese Datei nennt den Grund, keine Zahl, die sie nicht belegen kann. Sie verlassen `advisory` als Abschluss-Gate von Welle D, nicht einzeln.

`FID-006` gehört nicht zu dieser Kohorte und geht nicht mit ihr ab. Er ist aus dem gewöhnlichen Grund `advisory`: Seine Fail-Patterns — `payload.get("servers", [])` und eine fest verdrahtete Schreibweise der Kopfzeile — sind das normale Idiom, `enforced` auf `high` am Merge-Tag hätte also fast jeden Datenquellen-Server rot gefärbt, für eine Eigenschaft, nach der nie jemand gefragt hat. Er verlässt `advisory` nach dem ersten Portfolio-Durchlauf, der zeigt, wie viele Server die Antwortstruktur bestätigen und wie oft das Normalisieren der Schreibweise die ehrliche Antwort ist statt einer Ausrede.

**Advisory versteckt nichts.** Nur das Veto entfällt. Ein Advisory-Finding auf blockierender Severity wird auch bei grünem Verdikt namentlich genannt, damit eine spätere Promotion eine Entscheidung ist und keine Überraschung.

Der Katalog ist autoritativ, nicht die Ergebnisdatei — deshalb `--checks-dir`:

```bash
python tools/aggregate_results.py aggregate verification-results.json \
    --checks-dir checks/ --out summary.json
```

## Audit-Workflow (Kurzform)

1. **Profil laden** — Server-Eigenschaften aus Notion-Audit-Tracker oder via Inferenz aus dem Repo
2. **Katalog laden** — alle 120 Checks parsen
3. **Applicability-Filter** — nur passende Checks selektieren (z.B. stdio-only-Server überspringt OAuth-Checks)
4. **Check-Ausführung** — automatisiert (grep, AST, Config-Scan) oder als Code-Review-TODO pro Check
5. **Findings dokumentieren** — `templates/finding.md`
6. **Audit-Report** — `templates/audit-report.md`

Details siehe [`SKILL.md`](./SKILL.md).

## Woran ein Lauf verankert ist

Ein Ergebnis ist nur dann reproduzierbar, wenn beides festgehalten ist: der Massstab und das Gemessene.

| Anker | Wo | Was ohne ihn kaputtgeht |
|---|---|---|
| `catalog_hash` | `audit-meta.json` | Niemand kann sagen, welcher Katalog das Urteil erzeugt hat |
| `target_sha` | `audit-meta.json`, via `audit_init.py init --target-repo` | Ein Commit mitten im Lauf teilt den Report: Die früheren Checks beschreiben einen Baum, die späteren einen anderen, und die Mischung wird als ein Urteil präsentiert |

Beide werden vor dem Report erneut geprüft. `audit_init.py verify-target <run>` und das Pflicht-Gate `aggregate_results.py validate <run>` schlagen bei bewegtem Ziel fehl; `aggregate ... --previous <vorlauf>` hält fest, ob beide Läufe überhaupt denselben Katalog-Stand hatten.

**Wo sie abweichen, wird die Trendlinie verweigert statt korrigiert.** Zwei Audits desselben Servers sind nur dann ein Trend, wenn sie mit demselben Massstab gemessen wurden. Sonst ist «30 pass / 4 fail / 2 partial → x/y/z» nicht eine Differenz, sondern zwei verschiedene Messungen mit einem Pfeil dazwischen — im Lauf, aus dem diese Regel stammt, hätte der Pfeil einen Katalog von 36 gegen einen von 54 gespannt. Es gibt keine richtige Art, eine über einen Katalog gezählte Zahl von einer über einen anderen gezählten abzuziehen, und eine Fussnote überlebt das erste Zitieren nicht.

## Status-Werte

`pass`, `fail`, `partial`, `not_verified`, `todo`, `n/a` — siehe [`docs/verification-results-schema.md`](./docs/verification-results-schema.md).

`not_verified` ist der eine, der hier eine Erwähnung verdient. `OPS-004` verlangt ihn, seit der Check geschrieben wurde — ein `pass` beruht auf einem positiven Beleg, nicht auf der Abwesenheit eines Negativbelegs —, während das Schema den Wert nicht kannte: Wer die Regel befolgen wollte, bekam einen Schema-Fehler und trug am Ende `pass` ein, genau das Ergebnis, das der Check verbietet. Er hat jetzt einen eigenen Zähler und wird nirgends zu den bestandenen Checks addiert. Er blockiert kein Release, steht aber neben dem Urteil: Ein grünes Ergebnis über eine grosse unverifizierte Menge ist eine andere Behauptung als ein grünes Ergebnis über keine.

## Vergleiche verweigern leere Eingaben

Jeder Vergleichs-Helfer läuft über [`tools/compare_guard.py`](./tools/compare_guard.py) und wirft, statt zwei leere Mengen zu vergleichen. Ein Applicability-Diff meldete einmal «0 == 0, identisch» — beide Seiten hatten wegen eines falschen Pfads nichts geparst. Die Arithmetik stimmte, alles übrige nicht.

Das ist schlimmer als kein Vergleich. Ohne einen bleibt die Frage offen und wird irgendwann beantwortet; mit einem schliesst eine grüne Zeile sie mit Belegen, die nie erhoben wurden. Wo eine leere Seite tatsächlich die erwartete Antwort ist, sagt `--allow-empty` das ausdrücklich.

## Positionierung gegenüber verwandten Tools

| Tool | Kategorie | Fokus |
|---|---|---|
| `apisec-inc/mcp-audit` | Code-Scanner | Lokale MCP-Configs (Secrets, Shadow-APIs, AI-BOM, SARIF) |
| `ModelContextProtocol-Security/mcpserver-audit` (CSA) | Tutorial-Tool | Lehrt CWE/AIVSS-Methodik anhand von Beispiel-Servern |
| `qianniuspace/mcp-security-audit` | Dependency-Scanner | npm-Vulnerability-Scan für MCP-Pakete |
| **`malkreide/mcp-audit-skill`** | **Audit-Framework** | **Systematische Prüfung gegen kuratierten Best-Practice-Korpus + CH-Compliance** |

Komplementär nutzbar — keiner der Genannten ersetzt die anderen.

## Verwandte Repos

### Die MCP-Qualitätskette

Vier Skills, ein Lebenszyklus. Jeder beantwortet eine andere Frage, in der Reihenfolge, in der sie aufkommt — dieser kommt zuletzt. Seit der Zusammenführung liegen sie in **zwei** Repos: dieses trägt alle vier Skills, `mcp-continuous-auditor` ist die Laufzeit, die sie immer wieder fährt. Das gemeinsame GitHub-Topic ist [`mcp-quality-chain`](https://github.com/topics/mcp-quality-chain) und listet beide auf einer Seite.

| Phase | Skill | Seine Regeln in diesem Katalog |
|---|---|---|
| vor dem Bau | [`mcp-data-source-probe`](./skills/mcp-data-source-probe/) | liefert die Ground Truth, gegen die `FID-002` misst |
| im Bau | [`mcp-data-fidelity`](./skills/mcp-data-fidelity/) | [`FID-001`–`FID-006`](./checks/) |
| im Bau | [`mcp-transport-hardening`](./skills/mcp-transport-hardening/) | [`SDK-006`](./checks/SDK-006.md) + [`DEP-001`](./checks/DEP-001.md), [`ARCH-013`](./checks/ARCH-013.md), [`SEC-024`](./checks/SEC-024.md); seit seiner v2.0.0 zusätzlich [`ARCH-015`](./checks/ARCH-015.md)–[`ARCH-017`](./checks/ARCH-017.md), [`SCALE-008`](./checks/SCALE-008.md), [`SCALE-009`](./checks/SCALE-009.md)/[`SCALE-010`](./checks/SCALE-010.md), [`HITL-006`](./checks/HITL-006.md), [`SEC-025`](./checks/SEC-025.md)/[`SEC-026`](./checks/SEC-026.md); dazu [`OBS-008`](./checks/OBS-008.md) für dessen Regel 14 und [`OPS-010`](./checks/OPS-010.md) für dessen Regel 6 |
| nach dem Bau | **`mcp-audit`** | **Dieser Skill** — der Katalog selbst, in der Repo-Wurzel |

Fährt die Kette, ist aber kein Glied darin: [`mcp-continuous-auditor`](https://github.com/malkreide/mcp-continuous-auditor). Er beantwortet keine Frage im Lebenszyklus eines Servers — er stellt alle vier erneut, nach Zeitplan, und beantwortet «hält er morgen noch?». Der Vorfall hinter [`OPS-005`](./checks/OPS-005.md) stammt von dort: eine Testsuite, die kein Workflow je ausgeführt hat ([#29](https://github.com/malkreide/mcp-continuous-auditor/pull/29)).

Daneben, nicht Teil der Kette: [`mcp-builder`](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) — generische Bauanleitung von Anthropic, wird ergänzt und nicht ersetzt. Fremdes Repo, kann das Topic nicht tragen.

Die Mitgliedschaft steht an einer Stelle: [`docs/quality-chain.json`](./docs/quality-chain.json) — `members` nennt die vier Skills, `repos` die zwei Repos, die sie tragen. [`tools/check_quality_chain.py`](./tools/check_quality_chain.py) prüft wöchentlich, ob beide das Topic auf GitHub tatsächlich tragen — Metadaten, die keine Arbeitskopie testen kann, und genau deshalb hatten die Repos bis zum ersten Hinsehen kein einziges Topic gemeinsam.

Er stellt die Frage in **beide** Richtungen. «Trägt jedes deklarierte Repo das Topic?» ist die Hälfte, die auffällt, wenn jemand ein Repo hinzufügt und die Metadaten vergisst. Die andere fällt von selbst nie auf: ein Repo, das das Topic trägt und *nicht* deklariert ist. Genau das hat die Zusammenführung erzeugt — ein archiviertes Repo behält seine Topics, also standen die drei ehemaligen Skill-Repos weiter auf der Topic-Seite, während der Wächter grün war und das Manifest stimmte. Wer die Kette über GitHub sucht — den einen Weg, für den dieser Wächter existiert —, fand drei Gräber.

Jener Skill ist mit seiner v2.0.0 auf zwölf Regeln gegangen, entlang der Spec
`2026-07-28` — die beiden Seiten überlappen sich damit fast überall. Drei der
zwölf haben hier weiterhin kein Gegenstück: die über den Bind, der die App
erreichen muss — `SEC-016` sieht danach aus und ist der umgekehrte Fall, ein
*unbeabsichtigtes* `0.0.0.0` —, und zwei der drei zur Beweisführung,
Mutationstest und Harness-Fallen. Eine vierte, die Regel über Negativtests, ist
nur teilweise abgedeckt: `DRIFT-003` fängt die Klasse, einen Test der aus dem
falschen Grund besteht, aber nicht den Transportfall.

Das erste ist eine echte Lücke, der Rest eine Bereichsgrenze. Jener Skill sagt,
wie man eine Kontrolle verdrahtet und woran man sieht, dass sie trägt; dieser
Katalog prüft, ob sie da ist.

### Portfolio und Tracker

- [`malkreide` MCP-Server-Portfolio](https://github.com/malkreide?tab=repositories) — die Server, gegen die dieses Skill auditiert wird
- Notion **MCP Audit Tracker** — laufender Status aller Server-Audits (intern)
- Notion **MCP Server Portfolio** — Master-Inventar aller Server (intern)

## Wie dieses Repository gebaut ist

Vier Skills und ein Katalog liegen in diesem Baum. Die Laufzeit, die sie fährt, liegt in `mcp-continuous-auditor`, und die Linie zwischen beiden Repositories verläuft entlang des **Blast Radius**: Ein Katalog, der falsch ist, kostet ein falsches Audit; eine Laufzeit, die falsch ist, fährt Agenten gegen fremde Server. Das gehört nicht auf dasselbe Release-Rad.

```text
mcp-audit-skill/
├── SKILL.md            der mcp-audit-Skill selbst — viertes Glied der Kette
├── checks/             120 Check-Dateien, 12 Kategorien
├── skills/
│   ├── mcp-data-source-probe/    SKILL.md · reference/ · CHANGELOG
│   ├── mcp-data-fidelity/
│   └── mcp-transport-hardening/
├── tools/
│   ├── harness/        ein Kommando, vier Suiten
│   ├── suites/         mcp_audit · mcp_data_fidelity · mcp_data_source_probe · mcp_transport_hardening
│   ├── gates/          10 generische Gates, parametrisiert statt kopiert
│   └── check_quality_chain.py    GitHub-Metadaten, in beide Richtungen
├── tests/              eine Suite je Skill, dazu die Guards der Repo-Ebene
│   └── suites/         101 Mutationen — jede Prüfung hat einen Baum, auf dem sie rot wird
├── docs/quality-chain.json       die einzige Quelle der Mitgliedschaft
└── mcp-audit.skill     gebautes Archiv, auf Byte-Reproduzierbarkeit geprüft
```

### Eine Harness, vier Suiten

Vor der Zusammenführung trug jedes Skill-Repo seine eigene, teils wortgleiche Prüf-Mechanik. Jetzt gibt es `python -m tools.harness`.

| Suite | Was sie gegen den Baum hält | Checks | Mutationen |
|---|---|---:|---:|
| `audit` | Repo-Ebene: Ruff-Pin, Archiv-Reproduzierbarkeit, Ketten-Tabellen, Release-Zusagen | 15 | — |
| `probe` | Shell- und Python-Vorlagen, Schritt-Zählungen, Adoptions-Manifest | 9 | 45 |
| `fidelity` | Regelzahlen, Regel-zu-Check-Tabelle, Katalog-Drift | 6 | 36 |
| `transport` | Gegenbeispiel-Paare, offene Namen, Import gegen das gepinnte SDK | 7 | 20 |

Das sind **37 Harness-Checks** in einem Offline-Lauf, mit `--include-network` 38: `audit/13` hält das Git-Tag gegen den CHANGELOG und hat ohne Remote nichts zu lesen.

Die Nummern sind **suite-skopiert**: `audit/1` und `probe/1` gibt es beide, und Lückenlosigkeit wird je Suite erzwungen. Fehlt eine Nummer, sagt eine von zwei Tabellen warum. `ABSORBED` heisst: Die Zusage besteht weiter, einmal statt viermal, und nennt ihr neues Zuhause. `RETIRED` heisst: Der *Gegenstand* ist weg. Ein Registry-Test hält die Vereinigung beider gegen `1..N` und schlägt fehl, wenn eine Nummer in beiden steht.

### Woran die Prüfungen gehalten werden

| Regel | Warum sie nicht verhandelbar ist |
|---|---|
| Ein leeres Ergebnis ist ein Befund, kein Bestehen | `ruff check` auf einem Pfad, den es nicht gibt, liefert eine leere Trefferliste *und* Exit 0. Ohne Leer-Prüfung meldete das Gate «alles sauber», nachdem es seinen Gegenstand verloren hatte. |
| FAIL statt skip | Eine Prüfung, die nicht laufen kann, meldet einen Befund über die *Umgebung*, mit eigenem Text, damit er nicht mit einem über den Gegenstand verwechselt wird. «Nicht gelaufen» als «bestanden» zu melden ist die eine Auskunft, die schlimmer ist als keine. |
| Ein fehlender Anker ist ein Fehler | Verschwindet die Überschrift, gegen die eine Prüfung vergleicht, hat sie nichts mehr — und die naheliegende Implementierung meldet dafür «bestanden». Jede Anker-Entfernung hat eine eigene Mutation. |
| Jede Prüfung hat einen Baum, auf dem sie rot wird | 101 Mutationen, jede mit einer Zusicherung, *was* die Prüfung dann sagt. Zwei Anker-Tests halten die Zuordnung in beide Richtungen: keine Prüfung ohne Mutation, keine Mutation ins Leere. |

### Was zwischen den beiden Repositories läuft

`mcp-continuous-auditor` verweist auf dieses Repository unter `tree/v3.0.0/skills/…`, nicht unter `main`. Jeder dieser Links behauptet etwas darüber, was ein Skill *sagt*. Gegen `main` gerichtet kann so eine Behauptung aufhören zu stimmen, ohne dass sich etwas ändert und ohne dass es jemand sagt; gegen einen Tag gerichtet kann sie nur **veralten**, und das ist ein Zustand, den jemand sieht.

In der Gegenrichtung prüft [`tools/check_quality_chain.py`](./tools/check_quality_chain.py) wöchentlich die GitHub-Metadaten — und fragt in beide Richtungen: Trägt jedes deklarierte Repo das Topic, und trägt ein Repo es, das *nicht* im Manifest steht? Die zweite Frage fiel erst auf, als das Archivieren sie erzwang: Ein archiviertes Repo behält seine Topics, also zeigte die Topic-Seite fünf Einträge, wo zwei gelten.

## Status

**Version:** v3.4.0 — Gelesen ist nicht gelaufen. CI auf Ubuntu + Windows × py3.11 + py3.13. Siehe [CHANGELOG.md](./CHANGELOG.md) für die vollständige Release-History.

**Vollständigkeit:**
- ✅ Methodik (`SKILL.md`) und Templates (Finding, Audit-Report)
- ✅ Reference-Summary
- ✅ Check-Katalog: **120 Checks, alle 12 Kategorien vollständig**
- ✅ Slash-Command für Claude Code (`/audit-mcp <repo>`)
- ✅ Portfolio-Batch-Audit (`audit-portfolio.sh` für Multi-Server-Runs)
- ✅ Änderungserkennung für kontinuierliche Läufe (`tools/portfolio_changes.py`, Workflow-Vorlage unter `examples/`)
- ✅ Inventar-Gate (`./audit-portfolio.sh --verify-inventory`) — findet Server, die in `portfolio.yaml` fehlen, inklusive verschachtelter
- ✅ Notion-Sync (`audit-notion-sync.py` für bidirektionale Tracker-Integration)
- ✅ Vollständige Abdeckung beider Standards-Quellen (Hauptkatalog + Architektur-Anhang)

Künftige Erweiterungen kommen aus Real-World-Findings beim Portfolio-Audit, MCP-Spec-Updates oder neuen Compliance-Anforderungen (EU AI Act, Schweizer KI-Gesetz). Versions-Roadmap siehe [`docs/roadmap.md`](./docs/roadmap.md).

## Mitwirken

Korrekturen sind willkommen: ein Check, dessen Pass-Kriterium in der Praxis nicht trennscharf ist, eine Quelle, die sich weiterbewegt hat, ein Remediation-Pfad, der ins Leere führt.

Für neue Checks gilt die Anatomie der bestehenden: eine benannte Quelle, ein Pass-Kriterium, das zwei Auditoren gleich beantworten, ein Remediation-Pfad und ein Aufwands-Indikator. Ein Check ohne Quelle ist eine Meinung — und ein Pass-Kriterium, das Auslegung zulässt, macht den Katalog unreproduzierbar, also genau das, was er verhindern soll.

Besonders willkommen sind ergänzende Compliance-Layer anderer Jurisdiktionen (DSGVO-Spezifika, kantonale Datenschutzgesetze, sektorspezifische Vorgaben) sowie Real-World-Findings aus Portfolio-Audits, die einen bestehenden Check nachschärfen.

Vor einem grösseren Pull Request bitte ein Issue eröffnen, damit die Form vorher geklärt ist.

### Lokales Setup

Die Python-Helfer werden mit [Ruff](https://docs.astral.sh/ruff/) gelintet und formatiert. Einmalig pro Clone:

```
pip install pre-commit
pre-commit install
```

Die Hooks aus `.pre-commit-config.yaml` spiegeln den `lint`-Workflow — was lokal durchkommt, kommt auch in der CI durch. Zwei Details, die man kennen sollte:

- Der Hook nutzt Ruff in der Version, die in `.pre-commit-config.yaml` gepinnt ist, in einer eigenen isolierten Umgebung — nicht das lokal installierte Ruff. Dieser Pin muss die Version aus `requirements-lint.txt` nennen, der einzigen Quelle, aus der die CI-Workflows installieren; `tools/check_ruff_pin.py` erzwingt das, im Hook wie in der CI.
- `ruff format` formatiert die Dateien direkt um und lässt den Commit dann fehlschlagen. Die umformatierten Dateien stagen und erneut committen; `ruff check` meldet nur.

Alles über den ganzen Baum laufen lassen, ohne zu committen:

```bash
pre-commit run --all-files
pytest tests/ -q
python -m tools.harness           # 37 Harness-Checks über vier Suiten
```

**Wer etwas anfasst, das im Paket liegt** — einen Check, ein Template, `SKILL.md`, ein Werkzeug —, baut das Archiv im selben Commit neu:

```bash
python tools/build_skill.py
```

Sonst wird Gate 5 rot, und genau dafür ist es da: Das Archiv ist eine zweite Stelle, an der derselbe Inhalt steht, und eine zweite Stelle, die nichts erzwingt, driftet. Die Meldung nennt die Dateien, die auseinandergelaufen sind.

## Sicherheit

Dieses Repo liefert eine Methodik, Check-Definitionen und Helfer-Scripts — keinen laufenden Server. Das einzige installierbare Artefakt ist `mcp-audit.skill`, ein ZIP der in `skill-manifest.txt` aufgeführten Markdown- und Python-Dateien; es führt von sich aus nichts aus, und Check 5 hält es gegen die Quellen, damit das Heruntergeladene dem entspricht, was hier lesbar ist. Drei Dinge sind beim Betrieb relevant:

**Der Audit-Output enthält fremden Code.** `audit-portfolio.sh` klont die Repos deiner Server-Liste und ruft `claude -p` darauf non-interactive auf; unter `audits/` und `portfolio-logs/` landet Roh-Output der ausgeführten Befehle. Das ist der Audit-Trail und genau so gewollt — aber es kann interne Pfade, Hostnames oder Konfigurationsauszüge der auditierten Server enthalten. Vor dem Veröffentlichen eines Reports durchsehen.

**Zwei Dateien gehören nie in einen Commit.** `portfolio.yaml` ist `.gitignore`d, weil eine Server-Liste ein Inventar ist. Der `NOTION_TOKEN` gehört in die Shell-RC, nicht ins Repo — `audit-notion-sync.py` liest ihn ausschliesslich aus der Umgebung.

**Ein grünes Audit ist keine Sicherheitszusage.** Der Katalog prüft gegen veröffentlichte Best Practices, nicht gegen dein Bedrohungsmodell; er ist kein Vulnerability-Scanner. Die verbleibende Klasse — Prompt-Injection auf Tool-Description-Ebene — ist strukturell ungelöst und braucht organisatorische Kontrollen, wie oben unter SOLID beschrieben.

Fehler in einem Check gefunden, oder ein Pass-Kriterium, das falsch trennt? Bitte ein Issue eröffnen.

## Lizenz

MIT — siehe [`LICENSE`](./LICENSE).

## Kontext

Entwickelt im Rahmen des Swiss Public Data MCP Portfolio. Frei verwendbar von anderen Verwaltungen, Forschungsinstituten oder Privatpersonen, die MCP-Server systematisch auditieren wollen.

## Autor

[Hayal Oezkan](https://github.com/malkreide)
