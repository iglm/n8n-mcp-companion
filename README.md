# n8n-mcp-companion

Offline, dependency-free companion for working safely with exported n8n
workflow JSON alongside [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)
(MIT). It never connects to an n8n instance and never needs credentials.

Author: Lucas Mateo Tabares Franco. License: MIT (see `LICENSE`).

## Why

Before an AI assistant (or a human) reads a workflow export, you usually want
three things without touching production:

1. **Inventory** — which node types, credential *types*, triggers and tags
   are in the export, counted, with no secret values; plus counts of Code
   nodes, crypto-in-Code nodes, expression-bearing nodes and malformed
   workflows (upstream issues #762/#1037/#401, adopted 2026-12-12).
2. **Validation** — structural problems (missing node type, duplicate node
   names/ids, connections pointing at unknown nodes, malformed JSON shape)
   reported before anything is imported anywhere.
3. **Credential redaction** — a copy of the workflow with secret-looking
   values replaced by `[REDACTED]`, safe to paste into an issue, a PR
   description or a chat.

## Usage

```bash
python3 -m n8n_mcp_companion inventory examples/synthetic-workflow.json
python3 -m n8n_mcp_companion validate  examples/synthetic-workflow.json
python3 -m n8n_mcp_companion redact    examples/synthetic-workflow.json -o /tmp/redacted.json
# run from src/ on PYTHONPATH, or: PYTHONPATH=src python3 -m n8n_mcp_companion ...
```

Exit codes: `0` ok, `1` validation problems found, `2` unreadable input.

## Safety model

- Input is a local file only. No network, no n8n API, no environment secrets.
- Redaction is key-based (`api_key`, `token`, `password`, `secret`,
  `authorization`, `private_key`, …) plus value patterns (`Bearer …`,
  `sk-…`, long hex/base64 assigned to a secret-looking key). Credential
  *references* in n8n exports (`{"id": …, "name": …}` under `credentials`)
  keep their type and name so the inventory stays useful; only secret
  values are removed.
- Redaction is a safety net, not a guarantee: review the output before
  sharing. When in doubt, do not share the export.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

All fixtures are synthetic; no real workflow or credential is used anywhere
in this repository.


## Structure

```text
src/n8n_mcp_companion/   inventory, validation and redaction (stdlib only)
examples/                synthetic workflow export for trying it out
tests/                   unittest suite, synthetic fixtures only
```

## Status

Active companion, maintained alongside real use. It stays offline by
design: if a workflow cannot be checked from its exported JSON, that is
reported as a limit instead of reaching for credentials or a live
instance.

## Credit and license

MIT. Author: **Lucas Mateo Tabares Franco**. Origin credit:
[czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT), the
project this companion sits beside; no code is copied from it.

---

*Cierre (revisión 2026-12-13): activo y en mantenimiento por la casa. Uso: seguir Usage; trabaja sin red sobre JSON exportado y redacta credenciales antes de compartir. Sin claves, tokens ni datos privados en este README; los secretos viven fuera del repositorio, en el almacén seguro. Autor: Lucas Mateo Tabares Franco.*
