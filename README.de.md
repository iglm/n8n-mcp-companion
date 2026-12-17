# n8n-mcp-companion

**Idiomas / Languages:** [Español](README.md) · [English](README.en.md) · [中文（简体）](README.zh-CN.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [हिन्दी](README.hi.md)

Offline-Companion ohne Abhängigkeiten für sicheres Arbeiten mit exportiertem n8n-Workflow-JSON neben [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT). Er verbindet sich nie mit einer n8n-Instanz und braucht nie Anmeldedaten.

Autor: Lucas Mateo Tabares Franco. Lizenz: MIT (siehe `LICENSE`).

## Warum

Bevor ein KI-Assistent (oder ein Mensch) einen Workflow-Export liest, möchte man normalerweise drei Dinge, ohne die Produktion zu berühren:

1. **Inventar** — welche Knotentypen, Anmeldedaten-*Typen*, Trigger und Tags im Export sind, gezählt, ohne geheime Werte; plus Zählungen von Code-Knoten, crypto-in-Code-Knoten, ausdruckstragenden Knoten und fehlerhaften Workflows (Upstream-Issues #762/#1037/#401, übernommen 2026-12-12).
2. **Validierung** — strukturelle Probleme (fehlender Knotentyp, doppelte Knotennamen/-ids, Verbindungen zu unbekannten Knoten, fehlerhafte JSON-Form), gemeldet, bevor irgendetwas irgendwo importiert wird.
3. **Schwärzung von Anmeldedaten** — eine Kopie des Workflows, in der geheim aussehende Werte durch `[REDACTED]` ersetzt sind, sicher zum Einfügen in ein Issue, eine PR-Beschreibung oder einen Chat.

## Verwendung

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

Exit-Codes: `0` ok, `1` Validierungsprobleme gefunden, `2` unlesbare Eingabe.

## Sicherheitsmodell

- Die Eingabe ist nur eine lokale Datei. Kein Netzwerk, keine n8n-API, keine Umgebungsgeheimnisse.
- Die Schwärzung erfolgt schlüsselbasiert (`api_key`, `token`, `password`, `secret`, `authorization`, `private_key`, …) plus Wertmuster (`Bearer …`, `sk-…`, langes Hex/Base64, das einem geheim aussehenden Schlüssel zugewiesen ist). Anmeldedaten-*Referenzen* in n8n-Exporten (`{"id": …, "name": …}` unter `credentials`) behalten ihren Typ und Namen, damit das Inventar nützlich bleibt; nur geheime Werte werden entfernt.
- Schwärzung ist ein Sicherheitsnetz, keine Garantie: Prüfe die Ausgabe vor dem Teilen. Im Zweifel teile den Export nicht.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Alle Fixtures sind synthetisch; kein echter Workflow oder echte Anmeldedaten werden irgendwo in diesem Repository verwendet.

## Struktur

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## Status

Aktiver Companion, neben realer Nutzung gepflegt. Er bleibt per Design offline: Wenn ein Workflow nicht aus seinem exportierten JSON geprüft werden kann, wird das als Grenze gemeldet, statt auf Anmeldedaten oder eine Live-Instanz zurückzugreifen.

## Credit und Lizenz

MIT. Autor: **Lucas Mateo Tabares Franco**. Ursprungs-Credit: [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT), das Projekt, neben dem dieser Companion sitzt; kein Code wird daraus kopiert.

---

*Abschluss (Überprüfung 2026-12-13): aktiv und vom Haus gepflegt. Verwendung: Verwendung folgen; arbeitet offline mit exportiertem JSON und schwärzt Anmeldedaten vor dem Teilen. Keine Schlüssel, Tokens oder privaten Daten in diesem README; Geheimnisse leben außerhalb des Repositorys im sicheren Speicher. Autor: Lucas Mateo Tabares Franco.*

<!-- donaciones-lucas-mateo -->
## Dieses Projekt unterstützen

Dieses Projekt ist unter seiner Lizenz kostenlos und Open Source und wird es bleiben. Wenn es dir nützlich ist und du die Arbeit von Lucas Mateo Tabares Franco unterstützen möchtest, kannst du freiwillig spenden. Eine Spende ist keine Voraussetzung für die Nutzung, kauft keine Funktionen oder keinen Support und ändert die Lizenz nicht.

- **Binance Pay ID (Binance-UID):** `73300140`

<details>
<summary>Kryptowährungs-Spende</summary>

- **USDT (BEP20- / BNB-Smart-Chain-Netzwerk):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (Bitcoin-Netzwerk):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (Tron- / TRC20-Netzwerk; Mindesteinzahlung >0,99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Verwende nur das für jeden Vermögenswert angegebene Netzwerk; das Senden über ein anderes Netzwerk kann zum Verlust der Mittel führen.
</details>
