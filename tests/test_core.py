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
        self.assertEqual(inv["node_type_versions"]["n8n-nodes-base.webhook@2.3"], 1)
        self.assertEqual(inv["node_type_versions"]["n8n-nodes-base.httpRequest@4.5"], 1)

    def test_api_list_shape(self):
        self.assertEqual(inventory({"data": [EXAMPLE, EXAMPLE]})["workflows"], 2)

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

    def test_missing_type_version_and_position_flagged(self):
        # Upstream validate_workflow requires both; catch it offline.
        wf = {"nodes": [{"name": "A", "type": "x", "id": "1"}],
              "connections": {}}
        problems = "\n".join(validate(wf))
        self.assertIn("missing 'typeVersion'", problems)
        self.assertIn("missing 'position'", problems)
        # An expression value is present, not empty (upstream #1037):
        # structural validation must not flag it.
        ok = {"nodes": [{"name": "A", "type": "x", "id": "1",
                         "typeVersion": 1, "position": [0, 0],
                         "parameters": {"title": "={{ $json.title }}"}}],
              "connections": {}}
        self.assertEqual(validate(ok), [])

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

    def test_original_untouched(self):
        redact(EXAMPLE)
        self.assertIn("SYNTHETIC-FAKE-TOKEN-0000", json.dumps(EXAMPLE))

if __name__ == "__main__":
    unittest.main()
