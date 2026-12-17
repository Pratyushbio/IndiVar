
"""Population Evidence Agent for IndiVar."""

def investigate_population_evidence(record):
    """Extract and organise Indian and global population evidence."""

    def get_value(*keys):
        for key in keys:
            if key in record:
                return record[key]
        return None

    result = {
        "agent": "Population Evidence Agent",
        "status": "evidence_extracted",

        "variant_id": get_value("variant_id", "variant_id_reconstructed"),
        "gene": get_value("gene", "SYMBOL"),

        "genomeindia": {
            "allele_frequency": get_value("genomeindia_af"),
            "allele_count": get_value("genomeindia_ac"),
            "allele_number": get_value("genomeindia_an"),
            "population_context": "Indian population"
        },

        "gnomad_exomes": {
            "global_allele_frequency": get_value("exome_af"),
            "south_asian_allele_frequency": get_value("sas_exome_af")
        },

        "gnomad_genomes": {
            "global_allele_frequency": get_value("genome_af"),
            "south_asian_allele_frequency": get_value("sas_genome_af")
        },

        "gnomad_status": get_value("gnomad_status"),

        "evidence_gaps": [],
        "interpretation_limitations": [
            "Population frequency is not a clinical diagnosis.",
            "South Asian gnomAD frequency is not India-specific.",
            "Exome and genome frequencies must be interpreted separately.",
            "Missing frequency is not equivalent to zero frequency."
        ],

        "pathogenicity_assigned": False,
        "human_review_required": True
    }

    frequency_fields = {
        "GenomeIndia allele frequency":
            result["genomeindia"]["allele_frequency"],
        "gnomAD global exome frequency":
            result["gnomad_exomes"]["global_allele_frequency"],
        "gnomAD South Asian exome frequency":
            result["gnomad_exomes"]["south_asian_allele_frequency"],
        "gnomAD global genome frequency":
            result["gnomad_genomes"]["global_allele_frequency"],
        "gnomAD South Asian genome frequency":
            result["gnomad_genomes"]["south_asian_allele_frequency"]
    }

    for label, value in frequency_fields.items():
        if value is None:
            result["evidence_gaps"].append(
                label + " unavailable"
            )

    return result
