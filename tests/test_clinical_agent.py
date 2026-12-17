import unittest
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from indivar.agents.clinical_agent import investigate_clinical_evidence

class TestClinicalEvidenceAgent(unittest.TestCase):

    def setUp(self):
        self.record = {
            "ClinVar_CLNSIG": "Uncertain_significance",
            "ClinVar_ID": 1,
            "ClinVar": 1,
            "accession": "VCV000000001",
            "clinical_significance": None,
            "review_status": None,
            "retrieval_status": "Synthetic",
            "ClinVar_CLNDN": "Synthetic_phenotype",
            "Phenotype_category": "Synthetic phenotype category"
        }
        self.result = investigate_clinical_evidence(self.record)

    def test_source_annotation_preserved(self):
        self.assertEqual(
            self.result["source_annotation"],
            "Uncertain_significance"
        )

    def test_synthetic_clinvar_identifiers_preserved(self):
        self.assertEqual(str(self.result["clinvar_id"]), "1")
        self.assertEqual(self.result["accession"], "VCV000000001")

    def test_missing_independent_classification_preserved(self):
        self.assertIsNone(self.result["independent_api_classification"])
        self.assertIsNone(self.result["api_review_status"])

    def test_pathogenicity_not_assigned(self):
        self.assertFalse(self.result["pathogenicity_assigned"])

    def test_human_review_required(self):
        self.assertTrue(self.result["human_review_required"])

    def test_no_external_retrieval_claimed(self):
        self.assertFalse(self.result["external_retrieval_performed"])

if __name__ == "__main__":
    unittest.main()
