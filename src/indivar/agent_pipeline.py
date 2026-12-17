
"""Integrated IndiVar evidence-agent pipeline."""

import json
from pathlib import Path

from indivar.evidence_loader import load_evidence
from indivar.agents.evidence_router import get_evidence_layer
from indivar.agents.clinical_agent import investigate_clinical_evidence
from indivar.agents.population_agent import investigate_population_evidence
from indivar.agents.functional_agent import investigate_functional_evidence
from indivar.agents.literature_agent import investigate_literature_evidence
from indivar.agents.synthesis_agent import synthesize_evidence
from indivar.agents.provenance import build_agent_provenance


def run_indivar_agent_pipeline(
    evidence_path,
    output_dir,
    expected_variant=None,
    literature_records=None
):
    """Execute all evidence agents and generate consolidated output."""

    evidence = load_evidence(
        evidence_path,
        expected_variant=expected_variant
    )

    # Execute the three core agents through the evidence router
    clinical = investigate_clinical_evidence(
        get_evidence_layer(evidence, "clinical")
    )

    population = investigate_population_evidence(
        get_evidence_layer(evidence, "population")
    )

    functional = investigate_functional_evidence(
        get_evidence_layer(evidence, "functional")
    )

    # Organise supplied literature records; no retrieval is implied
    literature = investigate_literature_evidence(
        variant_id=evidence.get("variant_id"),
        gene=evidence.get("gene"),
        literature_records=literature_records
    )

    # Build source provenance for the three core agents
    agent_outputs = {
        "clinical": clinical,
        "population": population,
        "functional": functional
    }

    provenance = build_agent_provenance(
        evidence,
        agent_outputs
    )

    # Consolidate all evidence
    synthesis = synthesize_evidence(
        clinical,
        population,
        functional,
        literature
    )

    # Preserve identity from the original evidence package
    synthesis["variant_id"] = (
        synthesis.get("variant_id") or evidence.get("variant_id")
    )
    synthesis["gene"] = (
        synthesis.get("gene") or evidence.get("gene")
    )

    synthesis["provenance"] = provenance

    # Save output
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = (
        output_dir /
        f"{synthesis['variant_id']}_agent_evidence.json"
    )

    with open(output_file, "w") as f:
        json.dump(synthesis, f, indent=4, default=str)

    return {
        "status": "success",
        "variant_id": synthesis["variant_id"],
        "gene": synthesis["gene"],
        "output_path": str(output_file),
        "evidence_modules": list(synthesis["module_status"].keys()),
        "provenance_count": len(
            provenance["agent_provenance"]
        ),
        "human_review_required": synthesis[
            "interpretation"
        ]["human_review_required"]
    }
