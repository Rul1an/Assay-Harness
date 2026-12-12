import re
import unittest
from pathlib import Path


class Dispatch(unittest.TestCase):
    def test_recipes_can_select_their_own_default(self):
        workflow = (
            Path(__file__).resolve().parents[1] / ".github/workflows/harness-ci.yml"
        ).read_text()
        dispatch = workflow.split("assay_version:", 1)[1].split("probe_only:", 1)[0]
        self.assertNotRegex(dispatch, r"default:.*\d")
        recipes = re.findall(
            r'ASSAY_VERSION_INPUT:-v([\d.]+).*?min_required="([\d.]+)"', workflow, re.S
        )
        self.assertEqual(len(recipes), 2)
        for default, minimum in recipes:
            self.assertGreaterEqual(
                tuple(map(int, default.split("."))), tuple(map(int, minimum.split(".")))
            )

    def test_signed_recipe_includes_build_definition(self):
        import base64
        import json

        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/harness-ci.yml").read_text()
        fixture = re.search(
            r'fixture="(fixtures/[^"]+/input.dsse.example.json)"', workflow
        )[1]
        path = root / "harness" / fixture
        descriptor = json.loads(path.read_text())
        envelope = json.loads(
            (path.parent / descriptor["provenance"]["envelope_path"]).read_text()
        )
        statement = json.loads(base64.b64decode(envelope["payload"]))
        self.assertIn("buildDefinition", statement["predicate"])

        # The descriptor alone is identical for the historical and current recipes.
        for name in ("envelope_path", "trusted_key_path"):
            self.assertIn(".provenance." + name, workflow)
        self.assertIn("/tmp/dsse-inputs.sha256", workflow.split("name: supply-chain-dsse-carrier")[1])
