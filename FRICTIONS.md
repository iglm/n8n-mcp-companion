# Friction log (real local/synthetic use, 2026-12-11)

No production n8n, no real credentials. Upstream exercised locally:
`n8n-mcp@2.107.0` from npm in /tmp, MCP stdio, no `N8N_*` env vars.

1. **Companion redaction leak (fixed here, regression test added).**
   A plain token in the n8n HTTP Request header shape
   `{"name": "Authorization", "value": "plain-..."}` survived redaction
   because only the key `value` was inspected and the value matched no
   known pattern. Fixed by treating a secret-looking sibling `name` as
   marking its `value` secret. Test:
   `test_header_name_value_pair_plain_token_redacted`.
2. **Upstream `validate_workflow` is stricter than a minimal export.**
   It rejected the first synthetic example for missing `position` and
   `typeVersion` on every node, with concrete suggested versions
   (webhook 2.3, httpRequest 4.5, set 3.5). Useful, actionable errors;
   the example now carries both fields. Not an upstream bug.
3. **Without n8n credentials only the 7 offline tools appear**
   (`tools_documentation`, `search_nodes`, `get_node`, `validate_node`,
   `get_template`, `search_templates`, `validate_workflow`). Expected and
   safe by default; management `n8n_*` tools need explicit configuration.
4. **Telemetry banner on stderr at first run** with opt-out
   (`npx n8n-mcp telemetry disable`) and privacy policy link. Noted for
   any house deployment decision; nothing was configured against
   production in this exercise.

No small, proven upstream defect was found in this pass, so no external
PR was opened. A PR needs a reproduced upstream friction plus a distinct
verifier, per house method.

## Second pass (2026-12-11, later; synthetic only, upstream not reinstalled)

Upstream `n8n-mcp` was no longer present locally in this pass and no new
code was downloaded, so this pass exercised only the house companion.
All frictions below are **companion** frictions, fixed here with
regression tests (8 -> 12 tests, all green); none is an upstream defect
and no external PR is warranted.

5. **Embedded secrets leaked.** Redaction only checked secret-looking
   keys and whole-string patterns, so secrets inside a longer string
   survived: URL query (`?api_key=...&token=...`), URL userinfo
   (`https://user:pass@host`), `jsCode` assignments
   (`const apiKey = '...'`, `'X-Api-Key': '...'`), expressions
   (`={{ 'Bearer ...' }}`), and `Basic ...`/JWT/`xoxb-...` in notes.
   Fixed with embedded-string patterns that keep the non-secret prefix.
6. **Bare `token` key leaked** (scalar and `{"token": {"value": ...}}`):
   the key regex had `access_token`/`refresh_token` but not bare
   `token`. Fixed with `token(?![a-z])` (so `tokenizer` survives), and
   a secret key holding a dict/list now redacts every leaf.
7. **Header names `key` / `X-Custom-Key`** in name/value pairs leaked;
   now treated as secret-bearing header names.
8. **`validate` crashed or silently accepted broken connections:**
   `connections: {"A": "oops"}` raised `AttributeError` (traceback,
   no clear error); connections as a list, branch as a dict, target as
   a string, and a node without `name` were all reported valid.
   Now each is a named `PROBLEM:` with exit code 1.
9. **Over-redaction:** `author`/`authority`/`secretary`/`authType`
   matched the substring regex (`auth`/`secret`) and were redacted,
   losing useful metadata. Added to the safe-keys set.

Residual, honestly: redaction remains a safety net, not a guarantee
(split/concatenated secrets, generic base64 under an innocent key, and
unquoted code values can still survive); `inventory` alone on a
malformed `nodes` shape reports 0 nodes (run `validate` first);
an empty `nodes` list is accepted as structurally valid. Large
synthetic workflow (5,000 nodes) inventories/validates/redacts in
~0.2 s with no problems.

## Third pass (2026-12-12; upstream open issues classified, synthetic only)

Upstream `czlonkowski/n8n-mcp` checked via API this day: MIT license,
CONTRIBUTING present (fork, tests, allow maintainer edits), notifications
silenced (`subscribed: false, ignored: true`), **20 open issues and 42 open
PRs**. No production n8n, no credentials, nothing downloaded or executed
from upstream in this pass, so **no new upstream friction was reproduced
and no external PR was opened**. Classification of the open issues for
this companion:

- **Adopted here (safe, offline, tested):** #762 (prefer built-in Crypto
  node over Code scripts) -> inventory now counts `code_nodes` and
  `crypto_in_code_nodes`; #1037 (expression-set property read as empty)
  -> inventory counts `expression_nodes`, and this companion's validator
  stays structural so it never flags an expression value as empty;
  #401 (API coverage: credentials, tags) -> inventory counts workflow
  `tags` (names only); #904 (reproducible validation probe suite) ->
  the synthetic regression suite is that probe set for this companion
  (13 tests, all green); residual from pass 2 fixed: malformed `nodes`
  shapes now count as `malformed_workflows` instead of silently
  inventorying 0 nodes. No parameter value is ever emitted.
- **Already covered upstream, do not duplicate:** #1232 (published
  package omits `zod`) has open PR #1238; #549 (version compatibility
  docs) has open PR #1270; #1032/#1139/#834 (timeouts, concurrent
  `get_node` hang, execution no-response) have open PR #1046 on timeout
  budgets; expression validation has open PR #1165. This companion is
  dependency-free and offline, so none of those failure modes apply.
- **Noted, not adopted:** #1264 (n8n 3.x catalog notes) and #549 mean any
  house deployment must pin and record the n8n-mcp <-> n8n version pair
  before use; #985/#832 (SSRF denylists), #1034 (env fallback on token
  contexts), #509 (auth env vars ignored) and #35 (restrict to
  folder/workflow) reinforce the house rule: never point this companion
  (or an unscoped upstream) at production; #213 (Podman) and #433/#362
  (integration tests with mocks) do not apply to a stdlib offline tool;
  #903/#902 are upstream housekeeping/positioning.

Gate for any future external PR, same day as opening: reproduced
friction with synthetic data, distinct verifier, duplicate search,
license and CONTRIBUTING re-read. None of that was completed for a new
upstream defect in this pass, so the honest result is companion-only.
