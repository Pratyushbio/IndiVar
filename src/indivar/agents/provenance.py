SOURCE_MAPPING = {
    "clinical": "BRCA1_GenomeIndia_ClinVar_integrated.csv",
    "population": "BRCA1_Integrated_Population_Evidence.csv",
    "functional": "BRCA1_Integrated_Functional_Evidence.csv"
}

PUBLIC_SOURCE_LABELS = {
    "clinical": "clinical_evidence_source",
    "population": "population_evidence_source",
    "functional": "functional_evidence_source"
}


def build_agent_provenance(evidence, agent_outputs):
    gene = evidence.get("gene")
    variant_id = evidence.get("variant_id")

    if not gene or not variant_id:
        raise ValueError(
            "Evidence must contain gene and variant_id."
        )

    evidence_records = evidence.get("evidence_records", {})
    provenance = {}

    for agent_name, output in agent_outputs.items():
        if agent_name not in SOURCE_MAPPING:
            raise ValueError(f"Unknown agent: {agent_name}")

        source_layer = SOURCE_MAPPING[agent_name]
        records = evidence_records.get(source_layer, [])

        if not isinstance(records, list) or len(records) != 1:
            raise ValueError(
                f"Expected exactly one record for {source_layer}"
            )

        source_record = records[0]

        provenance[agent_name] = {
            "agent_name": output.get("agent"),
            "agent_status": output.get("status"),
            "source_file": PUBLIC_SOURCE_LABELS[agent_name],
            "source_record_count": len(records),
            "source_record": source_record,
            "variant_id": (
                source_record.get("variant_id")
                or source_record.get("variant_id_reconstructed")
                or variant_id
            ),
            "retrieval_performed": output.get(
                "external_retrieval_performed",
                output.get("retrieval_performed", False)
            )
        }

    return {
        "provenance_schema_version": "1.0",
        "gene": gene,
        "variant_id": variant_id,
        "agent_provenance": provenance
    }
