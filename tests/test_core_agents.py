import sys
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from indivar.agents.evidence_router import get_evidence_layer
from indivar.agents.clinical_agent import investigate_clinical_evidence
from indivar.agents.population_agent import investigate_population_evidence
from indivar.agents.functional_agent import investigate_functional_evidence


class TestIndiVarCoreAgents(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        evidence_path = (
            REPO_ROOT / "data" / "example"
            / "IndiVar_synthetic_demo.json"
        )

        with open(evidence_path, "r", encoding="utf-8") as f:
            cls.evidence = json.load(f)

        cls.clinical = investigate_clinical_evidence(
            get_evidence_layer(cls.evidence, "clinical")
        )
        cls.population = investigate_population_evidence(
            get_evidence_layer(cls.evidence, "population")
        )
        cls.functional = investigate_functional_evidence(
            get_evidence_layer(cls.evidence, "functional")
        )

    def test_all_three_agents_execute(self):
        self.assertIsInstance(self.clinical, dict)
        self.assertIsInstance(self.population, dict)
        self.assertIsInstance(self.functional, dict)

    def test_clinical_evidence_preserved(self):
        source = get_evidence_layer(self.evidence, "clinical")
        self.assertEqual(
            self.clinical["source_annotation"],
            source.get("ClinVar_CLNSIG")
        )

    def test_indian_population_frequency_preserved(self):
        source = get_evidence_layer(self.evidence, "population")
        self.assertEqual(
            self.population["genomeindia"]["allele_frequency"],
            source.get("genomeindia_af")
        )

    def test_population_agent_extracts_gene_from_symbol(self):
        source = get_evidence_layer(self.evidence, "population")
        self.assertEqual(source.get("SYMBOL"), "BRCA1")
        self.assertEqual(self.population["gene"], "BRCA1")

    def test_functional_consequence_preserved(self):
        source = get_evidence_layer(self.evidence, "functional")
        self.assertEqual(
            self.functional["variant_consequence"],
            source.get("consequence")
        )

    def test_no_agent_assigns_pathogenicity(self):
        for result in [
            self.clinical, self.population, self.functional
        ]:
            self.assertIs(result["pathogenicity_assigned"], False)

    def test_all_agents_require_human_review(self):
        for result in [
            self.clinical, self.population, self.functional
        ]:
            self.assertIs(result["human_review_required"], True)


if __name__ == "__main__":
    unittest.main()
