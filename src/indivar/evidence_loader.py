import json
from pathlib import Path

EXPECTED_LAYERS = {
    "BRCA1_Unified_Evidence_Dataset.csv",
    "BRCA1_Variant_Level_Evidence_Profile.csv",
    "BRCA1_Automated_Evidence_Investigation.csv",
    "BRCA1_Evidence_Synthesis_Provenance.csv",
    "BRCA1_Integrated_Functional_Evidence.csv",
    "BRCA1_Integrated_Population_Evidence.csv",
    "BRCA1_GenomeIndia_ClinVar_integrated.csv",
    "BRCA1_Domain_Mapped_Evidence.csv",
}

def load_evidence(json_path, expected_variant=None):
    """Load and validate an IndiVar evidence snapshot."""

    json_path = Path(json_path)

    if not json_path.exists():
        raise FileNotFoundError(f"Evidence file not found: {json_path}")

    with json_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    variant_id = data.get("variant_id")
    gene = data.get("gene")
    evidence = data.get("evidence_records", {})

    if not variant_id or not gene:
        raise ValueError("Variant ID or gene is missing.")

    if expected_variant and variant_id != expected_variant:
        raise ValueError(
            f"Variant mismatch: expected {expected_variant}, found {variant_id}"
        )

    missing_layers = EXPECTED_LAYERS - set(evidence.keys())

    if missing_layers:
        raise ValueError(
            f"Missing evidence layers: {sorted(missing_layers)}"
        )

    for name, records in evidence.items():
        if not isinstance(records, list) or len(records) != 1:
            raise ValueError(
                f"{name} must contain exactly one demonstration record."
            )

    return data
