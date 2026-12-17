# IndiVar
## Indian-Population-Aware Variant Evidence Investigation and Prioritisation Framework

IndiVar is a computational framework being developed to support structured
investigation, integration and transparent interpretation of genomic variant
evidence, with an initial focus on cancer susceptibility genes.

The initial demonstration uses a BRCA1 missense variant associated with
hereditary breast and ovarian cancer research.

## 1. Problem Statement

Variant interpretation requires evidence from multiple sources, including
clinical databases, population reference datasets, functional annotations and
published literature.

These sources may be incomplete, inconsistent or difficult to interpret
together. IndiVar aims to provide a reproducible workflow that organises
available evidence, identifies gaps and conflicts, preserves provenance and
supports research prioritisation.

## 2. Objectives

- Integrate evidence from multiple genomic resources.
- Incorporate Indian population variation data alongside global references.
- Identify missing, conflicting and incomplete evidence.
- Separate clinical classification from research prioritisation.
- Generate transparent, variant-level evidence reports.
- Develop a future AI-assisted and agentic layer for evidence retrieval, investigation and synthesis. The current v0.1.0 release is a deterministic prototype.

## 3. Current Computational Prototype

The current implementation contains two complementary workflows.

### 3.1 Deterministic Evidence Pipeline

1. Evidence loading and validation.
2. Variant identity verification.
3. Evidence interpretation.
4. Structured variant profile generation.
5. Markdown report generation.
6. End-to-end execution.

### 3.2 Integrated Evidence-Agent Pipeline

The current deterministic agent prototype includes:

1. Evidence-layer routing.
2. Clinical Evidence Agent.
3. Population Evidence Agent.
4. Functional Evidence Agent.
5. Literature evidence organisation module.
6. Evidence synthesis.
7. Provenance tracking.
8. Integrated agent pipeline.
9. Structured agent evidence report generation.

The three core evidence agents use deterministic extraction and
rule-based interpretation. They are not autonomous LLM-based agents.

Automated external evidence retrieval, RAG, LLM-assisted reasoning
and LangGraph orchestration remain planned enhancements.


## 4. Evidence Framework

IndiVar organises variant-related evidence into distinct evidence categories:

- **Clinical evidence:** Available clinical annotations and classification-related information.
- **Population evidence:** Allele frequency and allele count information from available population datasets.
- **Functional evidence:** Consequence annotations and computational functional predictions.
- **Literature evidence:** Literature records supplied to the current prototype.

The framework keeps evidence sources and their limitations distinguishable. Computational predictions are not treated as experimental validation, and population frequency is not used independently to assign pathogenicity.

### 4.1 Research Data and Public Demonstration Dataset

The IndiVar research prototype was developed using GenomeIndia-derived BRCA1 research evidence integrated with other available evidence sources. This research dataset informed the development and evaluation of the computational workflow.

The original research dataset and its derived outputs are not included in this public v0.1.0 release. Their redistribution and reuse conditions require further clarification.

Instead, the public repository provides `IndiVar_synthetic_demo.json`. This synthetic fixture preserves the expected input structure and evidence-layer organisation so that users can execute and inspect the software workflow.

**Important:** The synthetic fixture does not contain actual GenomeIndia, patient-derived, or verified biological evidence. Its outputs demonstrate software execution only. They do not establish biological validity, clinical validity, or population-specific accuracy.

## 5. Demonstration Dataset

The public demonstration uses the following synthetic variant identifier:

`SYNTHETIC_BRCA1_VARIANT_001`

The fixture contains eight evidence layers, with one example record per layer, to demonstrate evidence loading, interpretation, routing, synthesis, provenance tracking, and report generation.

All values are synthetic placeholders. They must not be interpreted as real variant observations, clinical classifications, or population frequencies.

## 6. Repository Structure

```text
IndiVar_v0.1.0/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── data/
│   └── example/
│       └── IndiVar_synthetic_demo.json
├── docs/
│   ├── architecture.md
│   ├── methodology.md
│   └── release_checklist.md
├── results/
│   └── synthetic_demo/
│       ├── SYNTHETIC_BRCA1_VARIANT_001_Evidence_Investigation_Report.md
│       └── SYNTHETIC_BRCA1_VARIANT_001_agent_evidence.json
├── src/
│   └── indivar/
│       ├── __init__.py
│       ├── agent_pipeline.py
│       ├── agent_report_generator.py
│       ├── evidence_interpreter.py
│       ├── evidence_loader.py
│       ├── pipeline.py
│       ├── report_generator.py
│       └── agents/
│           ├── __init__.py
│           ├── clinical_agent.py
│           ├── evidence_router.py
│           ├── functional_agent.py
│           ├── literature_agent.py
│           ├── population_agent.py
│           ├── provenance.py
│           └── synthesis_agent.py
└── tests/
    ├── __init__.py
    ├── test_agent_pipeline.py
    ├── test_clinical_agent.py
    ├── test_core_agents.py
    ├── test_pipeline.py
    ├── test_report_generator.py
    └── test_synthesis_agent.py
```

## 7. Running the Demonstration

The current release is a deterministic Python prototype and does not require external API access or third-party Python packages. It is compatible with Python 3.10+.

### 7.1 Set up the package import path

Run demonstration commands from the repository root.

On Linux or macOS:

```bash
export PYTHONPATH=src
```

On Windows PowerShell:

```powershell
$env:PYTHONPATH = 'src'
```

Alternatively, in a Python script or notebook:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / 'src'))
```

The current release is a deterministic Python prototype and does not require external API access or third-party Python packages.

### 7.2 Load the synthetic evidence

```python
from pathlib import Path
from indivar.evidence_loader import load_evidence

evidence_path = Path('data/example/IndiVar_synthetic_demo.json')
evidence = load_evidence(
    evidence_path,
    expected_variant='SYNTHETIC_BRCA1_VARIANT_001'
)
```

### 7.3 Run the deterministic evidence pipeline

```python
from indivar.pipeline import run_indivar_pipeline

result = run_indivar_pipeline(
    evidence_path=evidence_path,
    output_dir=Path('results/synthetic_demo'),
    expected_variant='SYNTHETIC_BRCA1_VARIANT_001'
)
```

### 7.4 Run the integrated evidence-agent pipeline

```python
from indivar.agent_pipeline import run_indivar_agent_pipeline

result = run_indivar_agent_pipeline(
    evidence_path=evidence_path,
    output_dir=Path('results/synthetic_demo'),
    expected_variant='SYNTHETIC_BRCA1_VARIANT_001',
    literature_records=[]
)
```

The integrated workflow executes the clinical, population, and functional evidence modules, the literature module, provenance tracking, and evidence synthesis. The current modules are deterministic prototypes, not fully autonomous LLM agents.

Generated reports and evidence outputs from this demonstration must be interpreted as synthetic software examples only.

## 8. Current Testing Status

The public v0.1.0 release candidate contains 30 automated tests covering:

- Evidence loading and validation.
- Variant identity checks.
- Clinical, population and functional evidence extraction.
- Evidence synthesis.
- Integrated evidence-agent pipeline execution.
- Provenance tracking.
- Markdown report generation.
- Essential scientific safeguards.

All 30 tests passed in the release-candidate environment, with zero failures and zero errors.

These tests assess software implementation behaviour. They do not establish independent biological validity, clinical diagnostic accuracy or clinical utility.

## 9. Important Scientific Limitations

- GenomeIndia-derived annotations must not be treated as independent
  clinical assertions.
- Population allele frequencies do not establish pathogenicity.
- South Asian gnomAD frequencies are not equivalent to India-specific
  population frequencies.
- Missing frequency data must not be interpreted as zero.
- SIFT and PolyPhen are computational predictions, not experimental
  functional assays.
- Discordant computational predictions must be distinguished from
  clinical classification conflicts.
- Research priority is not a clinical pathogenicity classification.
- Human expert review remains necessary.

The example data must be used in accordance with the applicable
database access and data-sharing conditions.

## 10. Planned Development

The following developments are planned beyond the current v0.1.0 prototype:

- Improve source-specific evidence adapters and data integration.
- Expand variant-level testing across additional genes and datasets.
- Add external literature retrieval and citation verification.
- Advance the deterministic evidence modules into AI-assisted evidence-investigation agents.
- Introduce LangGraph-based stateful orchestration and conditional workflows.
- Improve structured evidence synthesis and human-in-the-loop review.
- Expand independent biological and clinical validation.

## 11. Intended Application

IndiVar is being developed as a research-support framework for cancer
genomics, with an initial focus on hereditary breast and ovarian cancer
susceptibility and the investigation of variants in BRCA1 and related genes.

## 12. Disclaimer

IndiVar is an experimental research prototype. It is not intended to
replace clinical genetic testing, professional variant interpretation
or medical decision-making.
