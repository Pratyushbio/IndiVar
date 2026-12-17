# IndiVar: Evidence Integration and Interpretation Methodology

## 1. Objective

The methodology describes how IndiVar organises multiple evidence types
for structured investigation of genomic variants.

The initial demonstration focuses on a BRCA1 missense variant.

The framework is intended to support research investigation, not replace
clinical variant classification.

## 2. Variant Identification

Each variant is represented using its genomic coordinates and alleles:

- Chromosome
- Position
- Reference allele
- Alternate allele
- Gene
- Transcript, where available
- Protein consequence, where available

Variant identity must be checked consistently across evidence sources.

## 3. Clinical Evidence

Clinical evidence includes database annotations and available clinical
assertions.

The current demonstration uses GenomeIndia-derived records containing
ClinVar-related annotation fields and an independent ClinVar API retrieval
record.

The following fields must be distinguished:

- Source-provided ClinVar-related annotation.
- Independently retrieved ClinVar clinical significance.
- Review status.
- Disease or phenotype annotation.
- Retrieval status.

A retrieved database record does not necessarily mean that an independent
clinical classification was successfully obtained.

Missing clinical significance or review status must remain explicitly
unavailable.

## 4. Indian Population Evidence

GenomeIndia-derived allele frequencies are used to represent the
population evidence available in the current dataset.

Relevant fields include:

- Allele count (AC).
- Allele number (AN).
- Allele frequency (AF).
- Heterozygous and homozygous observations, where available.

These data describe population variation. They do not establish
clinical pathogenicity.

## 5. Global Population Evidence

gnomAD provides global population reference information.

The framework retains:

- Exome allele frequency.
- Genome allele frequency.
- South Asian exome allele frequency.
- South Asian genome allele frequency.

Exome and genome observations are not merged into a single frequency.

South Asian frequencies must not be described as India-specific frequencies.

Unavailable frequency observations are not treated as zero.

## 6. Functional and Computational Evidence

Functional annotation may include:

- Variant consequence.
- Predicted impact.
- Transcript information.
- Protein amino acid change.
- SIFT prediction and score.
- PolyPhen prediction and score.
- Other computational annotations when available.

Computational predictions are not equivalent to experimental functional
assays.

Disagreement between computational prediction tools is reported as
prediction discordance. It is not automatically treated as a clinical
classification conflict.

## 7. Protein Domain Context

The current BRCA1 demonstration uses approximate domain mapping.

The regions include:

- RING domain.
- Coiled-coil region.
- BRCT region.
- Other regions.

Domain boundaries should be checked against the appropriate reference
protein and transcript before making strong biological claims.

## 8. Evidence Integration

Evidence is assembled at the variant level.

The framework aims to preserve:

- Original source information.
- Source-specific evidence status.
- Missing evidence.
- Conflicting assertions.
- Computational prediction discordance.
- Population observations.
- Provenance and retrieval information.

Missing evidence must not be converted into a benign or pathogenic
interpretation.

## 9. Research Prioritisation

Research priority is a separate concept from clinical pathogenicity.

A variant may be prioritised for further investigation because of:
- Uncertain clinical annotation.
- Conflicting source annotations.
- Missing independent clinical evidence.
- Incomplete functional annotation.
- Population evidence requiring further assessment.

A high research-priority label does not mean that the variant is pathogenic.

## 10. Human Review

The framework retains human review as a necessary stage.

Unresolved evidence, conflicting assertions and incomplete annotations
should be examined by qualified experts before clinical interpretation.

## 11. Reproducibility and Quality Control

The computational workflow should preserve:
- Input evidence records.
- Variant identity checks.
- Processing outputs.
- Evidence provenance.
- Validation results.
- Generated reports.

Internal software tests assess implementation behaviour. They do not
establish independent biological or clinical validity.

## 12. Implemented Evidence-Agent Workflow

The current prototype uses a deterministic evidence-agent workflow.
The evidence-layer router directs source records to three specialised
modules: Clinical Evidence, Population Evidence and Functional Evidence.

A literature module organises supplied publication records. The evidence
synthesis module integrates the outputs, identifies evidence gaps and
disagreements, and preserves interpretation limitations.

A provenance module records available source and processing information.
The integrated pipeline combines these components and generates a
structured variant-level evidence investigation report.

The current agents use deterministic extraction and rule-based
interpretation. Automated external retrieval, RAG, LLM-based reasoning
and LangGraph orchestration are planned enhancements.

## 13. Scope and Limitations

The current prototype is a limited BRCA1 research demonstration.

The current evidence is not a cohort of cancer patients. The
GenomeIndia-derived BRCA1 dataset represents population variation with
associated annotations.

The current demonstration does not establish:
- Clinical diagnostic accuracy.
- Independent pathogenicity validation.
- Clinical utility.
- Comprehensive coverage of all BRCA1 variants.
- Performance of an implemented agentic AI system.

The deterministic evidence-agent workflow is implemented. Autonomous
LLM-based retrieval, reasoning and orchestration remain planned development.
