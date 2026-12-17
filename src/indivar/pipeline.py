from pathlib import Path
import json

from indivar.evidence_loader import load_evidence
from indivar.evidence_interpreter import interpret_evidence
from indivar.report_generator import generate_variant_report


def run_indivar_pipeline(
    evidence_path,
    output_dir,
    expected_variant=None
):
    """Run the IndiVar evidence investigation pipeline."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Stage 1: Load and validate evidence
    evidence = load_evidence(
        evidence_path,
        expected_variant=expected_variant
    )

    # Stage 2: Interpret structured evidence
    profile = interpret_evidence(evidence)

    # Stage 3: Generate report
    report = generate_variant_report(profile)

    variant_id = evidence["variant_id"]

    # Stage 4: Save outputs
    profile_path = output_dir / f"{variant_id}_profile.json"
    report_path = output_dir / f"{variant_id}_report.md"

    with profile_path.open("w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False, default=str)

    report_path.write_text(report, encoding="utf-8")

    return {
        "status": "success",
        "gene": evidence["gene"],
        "variant_id": variant_id,
        "evidence_layers": len(evidence["evidence_records"]),
        "profile_path": str(profile_path),
        "report_path": str(report_path)
    }
