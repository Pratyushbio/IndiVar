
"""Generate a human-readable IndiVar evidence investigation report."""

import json
from pathlib import Path


def generate_agent_evidence_report(json_path, output_dir):

    json_path = Path(json_path)
    output_dir = Path(output_dir)

    with open(json_path) as f:
        data = json.load(f)

    variant = data.get("variant_id", "Not available")
    gene = data.get("gene", "Not available")

    clinical = data.get("clinical_evidence", {})
    population = data.get("population_evidence", {})
    functional = data.get("functional_evidence", {})
    literature = data.get("literature_evidence", {})
    interpretation = data.get("interpretation", {})
    provenance = data.get("provenance", {})

    lines = []

    def add(text=""):
        lines.append(str(text))

    add(f"# IndiVar Evidence Investigation Report")
    add()
    add("## 1. Variant Identification")
    add(f"- **Gene:** {gene}")
    add(f"- **Variant:** {variant}")
    add(f"- **Pipeline status:** {data.get('status')}")
    add()

    add("## 2. Clinical Evidence Assessment")
    add(f"- Source annotation: {clinical.get('source_annotation')}")
    add(
        "- Independent clinical classification: "
        f"{clinical.get('independent_classification')}"
    )
    add(
        "- Human review required: "
        f"{clinical.get('human_review_required')}"
    )
    add()

    add("## 3. Population Evidence Assessment")

    genomeindia = population.get("genomeindia", {})
    exomes = population.get("gnomad_exomes", {})
    genomes = population.get("gnomad_genomes", {})

    add("### GenomeIndia")
    add(f"- Allele frequency: {genomeindia.get('allele_frequency')}")
    add(f"- Allele count: {genomeindia.get('allele_count')}")
    add(f"- Allele number: {genomeindia.get('allele_number')}")
    add(f"- Population context: {genomeindia.get('population_context')}")

    add("### gnomAD exomes")
    add(f"- Global AF: {exomes.get('global_allele_frequency')}")
    add(f"- South Asian AF: {exomes.get('south_asian_allele_frequency')}")

    add("### gnomAD genomes")
    add(f"- Global AF: {genomes.get('global_allele_frequency')}")
    add(f"- South Asian AF: {genomes.get('south_asian_allele_frequency')}")
    add(f"- Retrieval status: {population.get('gnomad_status')}")
    add()

    add("## 4. Functional Evidence Assessment")
    add(f"- Consequence: {functional.get('variant_consequence')}")
    add(f"- Impact: {functional.get('impact')}")

    transcript = functional.get("transcript", {})
    add(f"- Transcript: {transcript.get('transcript_id')}")
    add(f"- Amino-acid change: {transcript.get('amino_acids')}")

    sift = functional.get("sift", {})
    polyphen = functional.get("polyphen", {})

    add(f"- SIFT prediction: {sift.get('prediction')}")
    add(f"- SIFT score: {sift.get('score')}")
    add(f"- PolyPhen prediction: {polyphen.get('prediction')}")
    add(f"- PolyPhen score: {polyphen.get('score')}")

    add()
    add("Functional findings:")
    for item in functional.get("findings", []):
        add(f"- {item}")

    add()

    add("## 5. Literature Evidence")
    add(f"- Records available: {literature.get('literature_record_count')}")
    add(f"- Retrieval performed: {literature.get('retrieval_performed')}")
    add(
        "- Citation verification performed: "
        f"{literature.get('citation_verification_performed')}"
    )
    add()

    add("## 6. Evidence Conflicts")
    conflicts = data.get("evidence_conflicts", [])

    if conflicts:
        for item in conflicts:
            add(f"- **{item.get('type', 'Conflict')}:** "
                f"{item.get('description', 'Not available')}")
    else:
        add("- No conflicts recorded by the synthesis module.")

    add()
    add("## 7. Evidence Gaps")

    gaps_by_module = data.get("evidence_gaps_by_module", {})

    for module, gaps in gaps_by_module.items():
        add(f"### {module.title()}")
        if gaps:
            for gap in gaps:
                add(f"- {gap}")
        else:
            add("- No gaps recorded.")

    add()
    add("## 8. Integrated Interpretation")
    add(
        "- Clinical classification assigned: "
        f"{interpretation.get('clinical_classification_assigned')}"
    )
    add(
        "- Pathogenicity assigned: "
        f"{interpretation.get('pathogenicity_assigned')}"
    )
    add(
        "- Research priority assigned: "
        f"{interpretation.get('research_priority_assigned')}"
    )
    add(
        "- Human review required: "
        f"{interpretation.get('human_review_required')}"
    )
    add()

    add("## 9. Provenance")
    add(f"- Provenance schema version: {provenance.get('provenance_schema_version')}")

    agent_provenance = provenance.get("agent_provenance", {})
    for name, record in agent_provenance.items():
        add(f"### {name.title()} Agent")
        add(f"- Source file: {record.get('source_file')}")
        add(f"- Source record count: {record.get('source_record_count')}")
        add(
            "- Agent-initiated external retrieval: "
            f"{record.get('retrieval_performed')}"
        )
        source_record = record.get("source_record", {})
        if source_record.get("retrieval_status") is not None:
            add(
                "- Upstream source retrieval status: "
                f"{source_record.get('retrieval_status')}"
            )
        if source_record.get("vep_annotation_status") is not None:
            add(
                "- VEP annotation status: "
                f"{source_record.get('vep_annotation_status')}"
            )

    add()
    add("## 10. Limitations")
    for limitation in data.get("limitations", []):
        add(f"- {limitation}")

    add()
    add(
        "> This report is an evidence investigation output. "
        "It is not a clinical diagnosis or an independent pathogenicity "
        "classification. Human expert review remains necessary."
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{variant}_Evidence_Investigation_Report.md"
    output_file.write_text("\n".join(lines), encoding="utf-8")

    return str(output_file)
