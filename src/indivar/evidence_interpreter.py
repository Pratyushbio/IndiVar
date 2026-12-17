def first_record(evidence, filename):
    records = evidence["evidence_records"].get(filename, [])
    return records[0] if records else {}

def get_value(record, *keys):
    for key in keys:
        value = record.get(key)
        if value is not None and str(value).strip() not in ("", "nan", "None"):
            return value
    return None

def interpret_evidence(evidence):
    """Create a structured, traceable evidence profile."""

    unified = first_record(
        evidence, "BRCA1_Unified_Evidence_Dataset.csv"
    )
    clinical = first_record(
        evidence, "BRCA1_GenomeIndia_ClinVar_integrated.csv"
    )
    functional = first_record(
        evidence, "BRCA1_Integrated_Functional_Evidence.csv"
    )
    population = first_record(
        evidence, "BRCA1_Integrated_Population_Evidence.csv"
    )
    domain = first_record(
        evidence, "BRCA1_Domain_Mapped_Evidence.csv"
    )
    profile = first_record(
        evidence, "BRCA1_Variant_Level_Evidence_Profile.csv"
    )
    investigation = first_record(
        evidence, "BRCA1_Automated_Evidence_Investigation.csv"
    )

    return {
        "variant": {
            "gene": evidence["gene"],
            "variant_id": evidence["variant_id"],
            "hgvsc": get_value(unified, "hgvsc", "HGVSc"),
            "hgvsp": get_value(unified, "hgvsp", "HGVSp"),
            "domain": get_value(domain, "BRCA1_domain")
        },
        "clinical_evidence": {
            "genomeindia_clinvar_annotation": get_value(
                clinical, "ClinVar_CLNSIG"
            ),
            "disease_annotation": get_value(
                clinical, "ClinVar_CLNDN"
            ),
            "phenotype_category": get_value(
                clinical, "Phenotype_category"
            ),
            "clinvar_id": get_value(clinical, "ClinVar_ID"),
            "accession": get_value(clinical, "accession"),
            "api_classification": get_value(
                clinical, "clinical_significance"
            ),
            "api_review_status": get_value(
                clinical, "review_status"
            ),
            "api_retrieval_status": get_value(
                clinical, "retrieval_status"
            )
        },
        "functional_evidence": {
            "consequence": get_value(functional, "consequence"),
            "impact": get_value(functional, "impact"),
            "vep_transcript": get_value(
                functional, "vep_transcript_id"
            ),
            "vep_amino_acids": get_value(
                functional, "vep_amino_acids"
            ),
            "vep_status": get_value(
                functional, "vep_annotation_status"
            ),
            "sift_prediction": get_value(
                functional, "vep_sift_prediction"
            ),
            "sift_score": get_value(
                functional, "vep_sift_score"
            ),
            "polyphen_prediction": get_value(
                functional, "vep_polyphen_prediction"
            ),
            "polyphen_score": get_value(
                functional, "vep_polyphen_score"
            )
        },
        "population_evidence": {
            "genomeindia_af": get_value(
                population, "genomeindia_af"
            ),
            "genomeindia_ac": get_value(
                population, "genomeindia_ac"
            ),
            "genomeindia_an": get_value(
                population, "genomeindia_an"
            ),
            "gnomad_exome_af": get_value(
                population, "exome_af"
            ),
            "gnomad_genome_af": get_value(
                population, "genome_af"
            ),
            "south_asian_exome_af": get_value(
                population, "sas_exome_af"
            ),
            "south_asian_genome_af": get_value(
                population, "sas_genome_af"
            ),
            "gnomad_status": get_value(
                population, "gnomad_status"
            )
        },
        "research_assessment": {
            "clinical_category": get_value(
                profile, "clinical_category"
            ),
            "research_priority": get_value(
                profile, "research_priority"
            ),
            "priority_reasons": get_value(
                profile, "priority_reasons"
            ),
            "investigation_status": get_value(
                investigation, "investigation_status"
            ),
            "investigation_findings": get_value(
                investigation, "investigation_findings"
            ),
            "evidence_conflicts": get_value(
                investigation, "evidence_conflicts"
            ),
            "evidence_gaps": get_value(
                investigation, "evidence_gaps"
            ),
            "human_review_status": get_value(
                investigation, "human_review_status"
            ),
            "human_review_required": get_value(
                first_record(
                    evidence, "BRCA1_Evidence_Synthesis_Provenance.csv"
                ),
                "human_review_required"
            )
        }
    }
