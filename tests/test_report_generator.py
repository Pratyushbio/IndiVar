import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from indivar.agent_pipeline import run_indivar_agent_pipeline
from indivar.agent_report_generator import generate_agent_evidence_report


class TestIndiVarReportGenerator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.output_dir = Path(self.temp_dir.name)
        self.repo_root = Path(__file__).resolve().parents[1]

        evidence_path = (
            self.repo_root / "data" / "example"
            / "IndiVar_synthetic_demo.json"
        )

        result = run_indivar_agent_pipeline(
            evidence_path,
            self.output_dir / "pipeline_output",
            expected_variant="SYNTHETIC_BRCA1_VARIANT_001",
            literature_records=[]
        )

        self.json_path = Path(result["output_path"])

    def tearDown(self):
        self.temp_dir.cleanup()

    def generate_report(self, tmp):
        return Path(
            generate_agent_evidence_report(self.json_path, tmp)
        )

    def test_report_created(self):
        report = self.generate_report(self.output_dir / "report1")
        self.assertTrue(report.exists())
        self.assertGreater(report.stat().st_size, 0)

    def test_all_sections_present(self):
        report = self.generate_report(
            self.output_dir / "report2"
        ).read_text(encoding="utf-8")

        sections = [
            "Variant Identification",
            "Clinical Evidence Assessment",
            "Population Evidence Assessment",
            "Functional Evidence Assessment",
            "Literature Evidence",
            "Evidence Conflicts",
            "Evidence Gaps",
            "Integrated Interpretation",
            "Provenance",
            "Limitations"
        ]

        for section in sections:
            with self.subTest(section=section):
                self.assertIn(section, report)

    def test_markdown_line_breaks(self):
        report = self.generate_report(
            self.output_dir / "report3"
        ).read_text(encoding="utf-8")

        self.assertGreater(len(report.splitlines()), 10)
        self.assertNotIn(chr(92) + "n", report)

    def test_scientific_safeguards(self):
        report = self.generate_report(
            self.output_dir / "report4"
        ).read_text(encoding="utf-8")

        self.assertIn("Pathogenicity assigned: False", report)
        self.assertIn("Human review required: True", report)
        self.assertIn("Human expert review remains necessary", report)
        self.assertIn("not a clinical diagnosis", report)


if __name__ == "__main__":
    unittest.main()
