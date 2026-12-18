# IndiVar Standalone B03 Evidence Investigator

## Fixed demonstration variant
- Gene: BRCA1
- HGVS: c.5193+15T>A
- Transcript: ENST00000357654
- Case ID: B03

This standalone runner retrieves ClinVar, Ensembl VEP, gnomAD and Europe PMC
evidence, runs four domain-specific evidence agents, synthesises their outputs,
and produces a Markdown report and JSON evidence bundle.

## Run
```bash
python -m pip install -r requirements.txt
python run_indivar_b03.py
```

Outputs are written to `IndiVar_B03_results/`.

## Outputs
- `evidence.json`: source retrieval results, agent outputs and synthesis.
- `IndiVar_Standalone_Evidence_Report.md`: human-readable evidence report.
- `IndiVar_v0.1.0_Comparison.json`: transparent capability comparison.

## Comparison boundary
The comparison file describes the architectural difference between frozen
IndiVar v0.1.0 and this retrieval-enabled runner. It is not a benchmark or a
claim of improved accuracy. To execute the frozen baseline, the unchanged
`src/indivar` package and a validated v0.1.0-compatible evidence snapshot are
required. This package does not modify v0.1.0.

## Important limitations
- This first standalone build is intentionally fixed to one BRCA1 variant.
- GenomeIndia is not connected. Do not treat South Asian gnomAD as India-specific.
- gnomAD API availability and variant matching must be checked in each run.
- VEP computational annotations are not experimental functional assays.
- Europe PMC search hits are candidates; full-text relevance and citation
  verification require human review.
- No pathogenicity classification is assigned. Human expert review is required.
- Network services may change, rate-limit requests or return incomplete data.
