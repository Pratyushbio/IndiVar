import json
import unittest
import tempfile
from pathlib import Path

from indivar.agent_pipeline import run_indivar_agent_pipeline


class TestSynthesisAgent(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.repo = Path('/content/gdrive/MyDrive/IndiVar/IndiVar_v0.1.0')
        cls.evidence_path = cls.repo / 'data/example/IndiVar_synthetic_demo.json'
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.output_dir = Path(cls.temp_dir.name)

        cls.result = run_indivar_agent_pipeline(
            evidence_path=cls.evidence_path,
            output_dir=cls.output_dir,
            expected_variant='SYNTHETIC_BRCA1_VARIANT_001',
            literature_records=[]
        )

        cls.output_path = Path(cls.result['output_path'])
        cls.data = json.loads(cls.output_path.read_text(encoding='utf-8'))

    @classmethod
    def tearDownClass(cls):
        cls.temp_dir.cleanup()

    def test_pipeline_execution_successful(self):
        self.assertEqual(self.result['status'], 'success')

    def test_output_file_created(self):
        self.assertTrue(self.output_path.exists())

    def test_all_evidence_modules_present(self):
        expected = [
            'clinical_evidence',
            'population_evidence',
            'functional_evidence',
            'literature_evidence'
        ]
        for key in expected:
            with self.subTest(module=key):
                self.assertIn(key, self.data)

    def test_synthesis_preserves_human_review(self):
        interpretation = self.data['interpretation']
        self.assertTrue(interpretation['human_review_required'])

    def test_no_pathogenicity_or_clinical_classification_assigned(self):
        interpretation = self.data['interpretation']
        self.assertFalse(interpretation['clinical_classification_assigned'])
        self.assertFalse(interpretation['pathogenicity_assigned'])
        self.assertFalse(interpretation['research_priority_assigned'])


if __name__ == '__main__':
    unittest.main()
