
"""Literature Evidence Agent for IndiVar."""

def investigate_literature_evidence(
    variant_id,
    gene,
    literature_records=None
):
    """
    Organise supplied literature records.

    This prototype does not perform external literature retrieval
    or independently verify published claims.
    """

    if literature_records is None:
        literature_records = []

    if not isinstance(literature_records, list):
        raise TypeError("literature_records must be a list.")

    organised_records = []
    evidence_gaps = []

    for index, record in enumerate(literature_records):

        if not isinstance(record, dict):
            evidence_gaps.append(
                f"Literature record {index + 1} has invalid format."
            )
            continue

        organised_records.append({
            "title": record.get("title"),
            "authors": record.get("authors"),
            "year": record.get("year"),
            "journal": record.get("journal"),
            "pmid": record.get("pmid"),
            "doi": record.get("doi"),
            "variant_relevance": record.get("variant_relevance"),
            "evidence_summary": record.get("evidence_summary"),
            "study_type": record.get("study_type"),
            "source": record.get("source")
        })

    if not organised_records:
        evidence_gaps.append(
            "No literature records supplied for investigation."
        )

    return {
        "agent": "Literature Evidence Agent",
        "status": "records_organised" if organised_records
                  else "awaiting_literature_records",

        "variant_id": variant_id,
        "gene": gene,

        "literature_records": organised_records,
        "literature_record_count": len(organised_records),

        "evidence_gaps": evidence_gaps,

        "retrieval_performed": False,
        "citation_verification_performed": False,
        "llm_interpretation_performed": False,

        "pathogenicity_assigned": False,
        "human_review_required": True
    }
