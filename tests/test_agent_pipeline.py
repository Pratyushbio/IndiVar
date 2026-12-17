import tempfile
import unittest
from pathlib import Path

from indivar.agent_pipeline import run_indivar_agent_pipeline


class TestIndiVarAgentPipeline(unittest.TestCase):

    def setUp(self):
        self.repo_root = Path(__file__).resolve().parents[1]
        self.evidence_path = (
            self.repo_root / "data" / "example"
            / "IndiVar_synthetic_demo.json"
        )
        self.synthetic_variant = "SYNTHETIC_BRCA1_VARIANT_001"

    def test_successful_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_indivar_agent_pipeline(
                self.evidence_path,
                tmp,
                expected_variant=self.synthetic_variant,
                literature_records=[]
            )

            self.assertEqual(result["status"], "success")
            self.assertEqual(result["gene"], "BRCA1")
            self.assertEqual(result["variant_id"], self.synthetic_variant)
            self.assertEqual(result["provenance_count"], 3)
            self.assertTrue(result["human_review_required"])
            self.assertTrue(Path(result["output_path"]).exists())

    def test_wrong_variant_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):
                run_indivar_agent_pipeline(
                    self.evidence_path,
                    tmp,
                    expected_variant="WRONG_VARIANT"
                )

    def test_missing_input_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing_file = Path(tmp) / "missing.json"
            with self.assertRaises(Exception):
                run_indivar_agent_pipeline(
                    missing_file,
                    Path(tmp) / "output"
                )

    def test_repeat_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = run_indivar_agent_pipeline(
                self.evidence_path,
                Path(tmp) / "run1",
                literature_records=[]
            )
            second = run_indivar_agent_pipeline(
                self.evidence_path,
                Path(tmp) / "run2",
                literature_records=[]
            )

            self.assertEqual(first["variant_id"], second["variant_id"])
            self.assertEqual(first["gene"], second["gene"])
            self.assertEqual(
                first["evidence_modules"],
                second["evidence_modules"]
            )


if __name__ == "__main__":
    unittest.main()
