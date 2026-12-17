
"""Evidence Synthesis Agent for IndiVar."""

def synthesize_evidence(
    clinical,
    population,
    functional,
    literature
):
    """Combine structured evidence without assigning pathogenicity."""

    evidence_modules = {
        "clinical": clinical,
        "population": population,
        "functional": functional,
        "literature": literature
    }

    evidence_gaps = {}
    module_status = {}

    for name, result in evidence_modules.items():
        if not isinstance(result, dict):
            raise TypeError(f"{name} evidence must be a dictionary.")

        evidence_gaps[name] = result.get("evidence_gaps", [])
        module_status[name] = result.get("status", "unknown")

    computational_findings = functional.get("findings", [])

    clinical_annotation = clinical.get("source_annotation")
    independent_classification = clinical.get(
        "independent_api_classification"
    )

    prediction_discordance = any(
        "discordant computational predictions" in str(item).lower()
        for item in computational_findings
    )

    evidence_conflicts = []

    if prediction_discordance:
        evidence_conflicts.append({
            "type": "computational_prediction_discordance",
            "description": (
                "SIFT and PolyPhen show discordant computational predictions. "
                "This is not automatically a clinical classification conflict."
            )
        })

    if clinical_annotation is not None and independent_classification is None:
        evidence_gaps.setdefault("clinical", []).append(
            "Independent clinical classification unavailable."
        )

    all_gaps = [
        f"{module}: {gap}"
        for module, gaps in evidence_gaps.items()
        for gap in gaps
    ]

    return {
        "agent": "Evidence Synthesis Agent",
        "status": "synthesis_completed",

        "variant_id": clinical.get("variant_id")
            or population.get("variant_id")
            or functional.get("variant_id")
            or literature.get("variant_id"),

        "gene": clinical.get("gene")
            or population.get("gene")
            or literature.get("gene"),

        "module_status": module_status,

        "clinical_evidence": {
            "source_annotation": clinical_annotation,
            "independent_classification": independent_classification,
            "human_review_required": clinical.get(
                "human_review_required", True
            )
        },

        "population_evidence": population,

        "functional_evidence": functional,

        "literature_evidence": literature,

        "evidence_conflicts": evidence_conflicts,
        "evidence_gaps_by_module": evidence_gaps,
        "consolidated_evidence_gaps": all_gaps,

        "interpretation": {
            "clinical_classification_assigned": False,
            "pathogenicity_assigned": False,
            "research_priority_assigned": False,
            "human_review_required": True
        },

        "limitations": [
            "Synthesis is deterministic and rule-based.",
            "No LLM-based reasoning has been performed.",
            "No independent clinical classification is generated.",
            "Population frequency is not clinical evidence of pathogenicity.",
            "Human expert review remains necessary."
        ]
    }
