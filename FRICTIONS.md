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
