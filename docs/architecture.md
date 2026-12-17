# IndiVar: System Architecture

## 1. Overview

IndiVar is a modular computational framework for genomic variant evidence
investigation, integration, research prioritisation and transparent reporting.

The architecture separates evidence loading, validation, specialised evidence
investigation, synthesis, provenance tracking and report generation.

The current implementation consists of a deterministic evidence pipeline
and an integrated deterministic evidence-agent pipeline.

## 2. Current Implemented Architecture

### 2.1 Deterministic Evidence Pipeline

The original pipeline performs structured evidence processing.

```text
Input Evidence JSON
        |
        v
Evidence Loader and Validation
        |
        v
Evidence Interpreter
        |
        v
Variant Evidence Profile
        |
        v
Markdown Report Generator
```

### 2.2 Integrated Evidence-Agent Pipeline

The integrated prototype routes variant-level source records to three
specialised deterministic evidence agents.

```text
Input Evidence JSON
        |
        v
Evidence Loader and Validation
        |
        v
Evidence-Layer Router
        |
        +-------------------+-------------------+
        |                   |                   |
        v                   v                   v
Clinical Evidence     Population Evidence   Functional Evidence
Agent                 Agent                 Agent
        |                   |                   |
        +-------------------+-------------------+
                            |
                            v
                    Literature Module
                            |
                            v
                    Evidence Synthesis
                            |
                            v
                    Provenance Integration
                            |
                            v
                    Integrated Evidence JSON
                            |
                            v
                    Evidence Report Generator
                            |
                            v
                    Human Review Required
```

The three core evidence agents use deterministic extraction and rule-based
interpretation. They are not autonomous LLM-based agents.

## 3. Implemented Software Modules

| Module | Responsibility |
|---|---|
| evidence_loader.py | Loads and validates evidence records |
| evidence_interpreter.py | Extracts and organises evidence layers |
| report_generator.py | Generates deterministic pipeline reports |
| pipeline.py | Coordinates the original evidence workflow |
| evidence_router.py | Routes source records to specialised agents |
| clinical_agent.py | Organises clinical annotations and evidence gaps |
| population_agent.py | Organises Indian and global population evidence |
| functional_agent.py | Organises functional annotations and prediction discordance |
| literature_agent.py | Organises supplied publication records |
| synthesis_agent.py | Integrates evidence outputs, disagreements and gaps |
| provenance.py | Records source and processing information |
| agent_pipeline.py | Coordinates integrated agent execution |
| agent_report_generator.py | Generates structured agent evidence reports |

## 4. Evidence Inputs

The current demonstration uses eight evidence layers:

1. Unified variant evidence dataset.
2. Variant-level evidence profile.
3. Automated evidence investigation.
4. Evidence synthesis and provenance.
5. Integrated functional evidence.
6. Integrated population evidence.
7. GenomeIndia-associated ClinVar annotation records.
8. BRCA1 domain-mapped evidence.

Each layer is retained as a separate source record in the demonstration
snapshot and routed to the relevant processing component.

## 5. Responsibilities of the Evidence Agents

### 5.1 Clinical Evidence Agent

- Organises source-provided clinical annotations.
- Extracts available clinical identifiers and assertions.
- Identifies classification and review-status gaps.
- Preserves uncertainty and human-review requirements.

### 5.2 Population Evidence Agent

- Extracts GenomeIndia allele frequency, allele count and allele number.
- Organises global and South Asian gnomAD frequency observations.
- Keeps exome and genome observations separate.
- Identifies unavailable population evidence.
- Does not infer pathogenicity from population frequency.

### 5.3 Functional Evidence Agent

- Organises variant consequence and impact annotations.
- Extracts transcript and protein-level information.
- Organises SIFT and PolyPhen predictions where available.
- Identifies computational prediction discordance.
- Distinguishes computational predictions from experimental evidence.

### 5.4 Literature Evidence Module

- Organises publication records supplied to the module.
- Records publication identifiers and available evidence summaries.
- Identifies missing literature evidence.
- Does not currently perform automated external literature retrieval.

### 5.5 Evidence Synthesis Module

- Integrates outputs from the specialised evidence agents.
- Identifies evidence agreement, disagreement and missing information.
- Distinguishes clinical annotation issues from computational prediction discordance.
- Preserves uncertainty and human-review requirements.
- Does not independently assign clinical pathogenicity.

### 5.6 Provenance Module

- Records source file and evidence-layer information.
- Maintains traceability between input records and agent outputs.
- Records available retrieval and processing information.
- Supports reproducibility and evidence auditing.

## 6. Proposed AI-Enhanced Architecture

The following capabilities are planned extensions and are not part of the
current deterministic implementation.

### 6.1 External Evidence Retrieval and RAG

- Connect to relevant clinical and population databases.
- Retrieve relevant scientific literature.
- Preserve source identifiers, retrieval dates and supporting evidence.
- Ground generated interpretations in retrieved evidence.

### 6.2 LLM-Assisted Evidence Investigation

- Introduce LLM-based reasoning within specialised evidence modules.
- Support structured evidence extraction and interpretation.
- Identify evidence conflicts and unresolved questions.
- Preserve explicit uncertainty and source traceability.

### 6.3 LangGraph Orchestration

- Coordinate specialised agent execution.
- Manage shared evidence state.
- Handle retrieval and processing failures.
- Support conditional workflows and review checkpoints.
- Coordinate synthesis and final report generation.

These enhancements will extend the existing deterministic modules rather
than replace their established scientific responsibilities.

## 7. Human-in-the-Loop Review

Human review is a required principle of the IndiVar framework.

The current implementation marks human review as required and preserves
evidence gaps and interpretation limitations. A dedicated interactive
human-review interface and approval workflow have not yet been implemented.

The intended review process should:

- Present evidence with source provenance.
- Flag unresolved clinical and computational disagreements.
- Avoid converting missing evidence into a benign conclusion.
- Allow qualified experts to review and document interpretation decisions.

## 8. Design Principles

- Modular and source-specific evidence processing.
- Reproducible and traceable outputs.
- Explicit handling of missing evidence.
- Separation of clinical classification and research prioritisation.
- Distinction between computational predictions and experimental evidence.
- Transparent uncertainty reporting.
- Human oversight.
- Clear separation between implemented and planned capabilities.

## 9. Current Development Status

### Implemented

- Evidence loading and validation.
- Deterministic evidence interpretation and integration.
- Clinical Evidence Agent.
- Population Evidence Agent.
- Functional Evidence Agent.
- Evidence-layer routing.
- Literature evidence organisation module.
- Evidence synthesis.
- Provenance tracking.
- Integrated evidence-agent pipeline.
- Structured agent evidence report generation.
- Automated software testing: 32 tests passed.

### Planned

- Automated external evidence retrieval.
- Literature retrieval and citation verification.
- Retrieval-augmented generation.
- LLM-assisted evidence reasoning.
- LangGraph orchestration.
- Shared agent state and advanced error handling.
- Interactive human-in-the-loop review.
- Independent validation using published variant datasets.
- Expansion to additional genes and disease contexts.

## 10. Scope and Limitations

The current demonstration is a limited BRCA1 research prototype.

The deterministic software tests establish implementation behaviour but
do not establish independent biological validity, clinical diagnostic
accuracy, clinical utility or external workflow validation.

The current framework does not replace professional clinical variant
interpretation or medical decision-making.
