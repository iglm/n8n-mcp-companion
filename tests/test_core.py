import json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from n8n_mcp_companion.core import inventory, validate, redact, REDACTED

EXAMPLE = json.loads((pathlib.Path(__file__).resolve().parents[1]
                      / "examples/synthetic-workflow.json").read_text())

class TestInventory(unittest.TestCase):
    def test_counts_without_values(self):
        inv = inventory(EXAMPLE)
        self.assertEqual(inv["workflows"], 1)
        self.assertEqual(inv["nodes"], 3)
        self.assertEqual(inv["credential_types"], {"httpHeaderAuth": 2})
        self.assertIn("n8n-nodes-base.webhook", inv["triggers"])
        self.assertNotIn("SYNTHETIC", json.dumps(inv))

    def test_api_list_shape(self):
        self.assertEqual(inventory({"data": [EXAMPLE, EXAMPLE]})["workflows"], 2)

    def test_tags_code_crypto_expression_and_malformed_counts(self):
        # Third pass 2026-12-12, from upstream open issues (synthetic only):
        # #762 crypto-in-Code, #1037 expression-set properties, #401 tags.
        # Counts only: no parameter value may appear in the inventory.
        wf = {"tags": [{"name": "sintetico"}, {"name": "sintetico"}, "otro"],
              "nodes": [
                  {"name": "C", "type": "n8n-nodes-base.code",
                   "parameters": {"jsCode": "const c = require('crypto');"
                                  " c.createHash('sha256'); // SYNTH-CODE-777"}},
                  {"name": "N", "type": "n8n-nodes-base.notion",
                   "parameters": {"title": "={{ $json.titulo_sintetico }}"}},
                  {"name": "H", "type": "n8n-nodes-base.httpRequest",
                   "parameters": {"url": "https://example.invalid/sintetico"}},
              ], "connections": {}}
        inv = inventory([wf, {"nodes": "oops"}, "not-a-workflow"])
        self.assertEqual(inv["tags"], {"otro": 1, "sintetico": 2})
        self.assertEqual(inv["code_nodes"], 1)
        self.assertEqual(inv["crypto_in_code_nodes"], 1)
        self.assertEqual(inv["expression_nodes"], 1)
        self.assertEqual(inv["malformed_workflows"], 2)
        self.assertEqual(inv["nodes"], 3)
        self.assertNotIn("SYNTH-CODE-777", json.dumps(inv))
        self.assertNotIn("titulo_sintetico", json.dumps(inv))

class TestValidate(unittest.TestCase):
    def test_example_valid(self):
        self.assertEqual(validate(EXAMPLE), [])

    def test_problems_found(self):
        bad = {"nodes": [{"name": "A"}, {"name": "A", "type": "x", "id": "1"},
                         {"name": "B", "type": "y", "id": "1"}],
               "connections": {"Ghost": {"main": [[{"node": "Nowhere"}]]}}}
        problems = "\n".join(validate(bad))
        for needle in ["missing 'type'", "duplicate node name",
                       "duplicate node id", "unknown node"]:
            self.assertIn(needle, problems)

    def test_broken_connections_reported_not_crash(self):
        # Regression 2026-12-11 (second pass): a string/list where the
        # connections object/branches belong crashed validate() with a
        # traceback, or was silently accepted as valid.
        cases = [
            {"nodes": [{"name": "A", "type": "t"}],
             "connections": {"A": "oops"}},
            {"nodes": [{"name": "A", "type": "t"}], "connections": ["A"]},
            {"nodes": [{"name": "A", "type": "t"}],
             "connections": {"A": {"main": {"node": "B"}}}},
            {"nodes": [{"name": "A", "type": "t"}],
             "connections": {"A": {"main": [["B"]]}}},
            {"nodes": [{"type": "t", "id": "1"}], "connections": {}},
        ]
        for wf in cases:
            self.assertTrue(validate(wf), wf)

class TestRedact(unittest.TestCase):
    def test_no_synthetic_secret_survives(self):
        text = json.dumps(redact(EXAMPLE))
        for secret in ["SYNTHETIC-FAKE-TOKEN-0000", "sk-syntheticfake",
                       "synthetic-fake-password"]:
            self.assertNotIn(secret, text)
        self.assertIn(REDACTED, text)

    def test_credential_reference_kept_but_extras_dropped(self):
        wf = {"nodes": [{"name": "N", "type": "t", "credentials":
              {"httpHeaderAuth": {"id": "1", "name": "Ref", "value": "leak-me-not"}}}]}
        ref = redact(wf)["nodes"][0]["credentials"]["httpHeaderAuth"]
        self.assertEqual(ref, {"id": "1", "name": "Ref"})

    def test_header_name_value_pair_plain_token_redacted(self):
        # Regression: plain (non-Bearer, non-sk-) tokens in n8n header
        # name/value pairs leaked before this fix.
        wf = {"nodes": [{"name": "H", "type": "t", "parameters":
              {"headerParameters": {"parameters": [
                  {"name": "Authorization", "value": "plain-synthetic-token-123"},
                  {"name": "Content-Type", "value": "application/json"}]}}}]}
        text = json.dumps(redact(wf))
        self.assertNotIn("plain-synthetic-token-123", text)
        self.assertIn("application/json", text)

    def test_embedded_secrets_in_url_and_code_redacted(self):
        # Regression 2026-12-11 (second pass): secrets embedded inside a
        # longer string (URL query/userinfo, jsCode, expression) leaked
        # because only whole-string patterns and secret keys were checked.
        wf = {"nodes": [
            {"name": "H", "type": "t", "parameters": {
                "url": "https://synthuser:SYNTH-PASS-333@example.invalid/api"
                       "?api_key=SYNTH-QUERY-111&mode=full&token=SYNTH-TOK-222"}},
            {"name": "C", "type": "t", "parameters": {
                "jsCode": "const apiKey = 'SYNTH-CODE-444'; "
                          "headers:{'X-Api-Key':'SYNTH-CODE-555',"
                          "Authorization:'Bearer SYNTH-CODE-666'}"}},
            {"name": "S", "type": "t", "parameters": {
                "note": "Basic c3ludGg6cGFzcw== "
                        "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzeW50aCJ9."
                        "SYNTHSIGNATURE123 xoxb-SYNTH-8888"}},
        ]}
        text = json.dumps(redact(wf))
        for secret in ["SYNTH-PASS-333", "SYNTH-QUERY-111", "SYNTH-TOK-222",
                       "SYNTH-CODE-444", "SYNTH-CODE-555", "SYNTH-CODE-666",
                       "c3ludGg6cGFzcw==", "SYNTHSIGNATURE123",
                       "xoxb-SYNTH-8888"]:
            self.assertNotIn(secret, text)
        # Non-secret parts stay readable.
        self.assertIn("mode=full", text)
        self.assertIn("example.invalid", text)

    def test_secret_key_with_dict_value_and_header_key_names(self):
        wf = {"nodes": [{"name": "H", "type": "t", "parameters": {
            "token": {"value": "SYNTH-DICT-999"},
            "headerParameters": {"parameters": [
                {"name": "X-Custom-Key", "value": "SYNTH-HDR-111"},
                {"name": "key", "value": "SYNTH-HDR-222"},
                {"name": "Content-Type", "value": "application/json"}]}}}]}
        text = json.dumps(redact(wf))
        for secret in ["SYNTH-DICT-999", "SYNTH-HDR-111", "SYNTH-HDR-222"]:
            self.assertNotIn(secret, text)
        self.assertIn("application/json", text)

    def test_author_metadata_not_redacted(self):
        wf = {"meta": {"author": "Lucas Mateo Tabares Franco",
                       "authentication": "headerAuth"}}
        out = redact(wf)
        self.assertEqual(out["meta"]["author"], "Lucas Mateo Tabares Franco")
        self.assertEqual(out["meta"]["authentication"], "headerAuth")

    def test_original_untouched(self):
        redact(EXAMPLE)
        self.assertIn("SYNTHETIC-FAKE-TOKEN-0000", json.dumps(EXAMPLE))

if __name__ == "__main__":
    unittest.main()
