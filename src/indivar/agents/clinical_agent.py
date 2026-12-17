def investigate_clinical_evidence(clinical_evidence):
    """
    Source-aware clinical evidence investigation.

    Accepts original GenomeIndia-integrated field names and
    normalised clinical evidence field names.
    Does not independently assign pathogenicity.
    """

    def get_value(*keys):
        for key in keys:
            value = clinical_evidence.get(key)
            if value is not None and str(value).strip().lower() not in (
                "", "none", "nan", "not available"
            ):
                return value
        return None

    annotation = get_value(
        "genomeindia_clinvar_annotation",
        "ClinVar_CLNSIG"
    )

    clinvar_id = get_value(
        "clinvar_id",
        "ClinVar_ID",
        "ClinVar"
    )

    accession = get_value("accession")

    api_classification = get_value(
        "api_classification",
        "clinical_significance"
    )

    review_status = get_value(
        "api_review_status",
        "review_status"
    )

    retrieval_status = get_value(
        "api_retrieval_status",
        "retrieval_status"
    )

    disease_annotation = get_value(
        "disease_annotation",
        "ClinVar_CLNDN"
    )

    phenotype_category = get_value("Phenotype_category")

    findings = []
    evidence_gaps = []

    if annotation is not None:
        findings.append(
            "Source-provided ClinVar-related annotation is available."
        )
    else:
        evidence_gaps.append(
            "Source-provided ClinVar-related annotation unavailable."
        )

    if api_classification is not None:
        findings.append(
            "Independent ClinVar API classification is available."
        )
    else:
        evidence_gaps.append(
            "Independent ClinVar API classification unavailable."
        )

    if review_status is not None:
        findings.append(
            "Independent ClinVar review status is available."
        )
    else:
        evidence_gaps.append(
            "Independent ClinVar review status unavailable."
        )

    if retrieval_status is not None:
        findings.append(
            f"ClinVar API retrieval status: {retrieval_status}."
        )
    else:
        evidence_gaps.append(
            "ClinVar API retrieval status unavailable."
        )

    return {
        "agent": "Clinical Evidence Agent",
        "status": "completed",
        "clinvar_id": clinvar_id,
        "accession": accession,
        "source_annotation": annotation,
        "disease_annotation": disease_annotation,
        "phenotype_category": phenotype_category,
        "independent_api_classification": api_classification,
        "api_review_status": review_status,
        "api_retrieval_status": retrieval_status,
        "findings": findings,
        "evidence_gaps": evidence_gaps,
        "pathogenicity_assigned": False,
        "human_review_required": True,
        "external_retrieval_performed": False
    }
