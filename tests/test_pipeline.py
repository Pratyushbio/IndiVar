
import sys
import unittest
import tempfile
from pathlib import Path

REPO = Path("/content/gdrive/MyDrive/IndiVar/IndiVar_v0.1.0")
sys.path.insert(0, str(REPO / "src"))

from indivar.pipeline import run_indivar_pipeline
from indivar.evidence_loader import load_evidence

EVIDENCE = REPO / "data" / "example" / "IndiVar_synthetic_demo.json"
EXPECTED_VARIANT = "SYNTHETIC_BRCA1_VARIANT_001"


class TestIndiVarPipeline(unittest.TestCase):

    def test_evidence_loader(self):
        evidence = load_evidence(
            EVIDENCE,
            expected_variant=EXPECTED_VARIANT
        )
        self.assertIsNotNone(evidence)

    def test_wrong_variant_is_rejected(self):
        with self.assertRaises(Exception):
            load_evidence(
                EVIDENCE,
                expected_variant="SYNTHETIC_WRONG_VARIANT"
            )

    def test_pipeline_execution(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result = run_indivar_pipeline(
                evidence_path=EVIDENCE,
                output_dir=Path(temp_dir),
                expected_variant=EXPECTED_VARIANT
            )
            self.assertEqual(result["status"], "success")
            self.assertTrue(Path(result["profile_path"]).exists())
            self.assertTrue(Path(result["report_path"]).exists())

    def test_report_contains_variant_identity(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result = run_indivar_pipeline(
                evidence_path=EVIDENCE,
                output_dir=Path(temp_dir),
                expected_variant=EXPECTED_VARIANT
            )
            report = Path(result["report_path"]).read_text(
                encoding="utf-8"
            )
            self.assertIn("BRCA1", report)
            self.assertIn(EXPECTED_VARIANT, report)
            self.assertIn("SIFT", report)
            self.assertIn("PolyPhen", report)


if __name__ == "__main__":
    unittest.main()
