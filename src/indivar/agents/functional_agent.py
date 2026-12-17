
"""Functional Evidence Agent for IndiVar."""

def investigate_functional_evidence(record):

    def get_value(*keys):
        for key in keys:
            if key in record:
                return record[key]
        return None

    sift_prediction = get_value("vep_sift_prediction")
    sift_score = get_value("vep_sift_score")
    polyphen_prediction = get_value("vep_polyphen_prediction")
    polyphen_score = get_value("vep_polyphen_score")

    findings = []
    evidence_gaps = []

    if sift_prediction is None:
        evidence_gaps.append("SIFT prediction unavailable")

    if polyphen_prediction is None:
        evidence_gaps.append("PolyPhen prediction unavailable")

    if sift_prediction is not None and polyphen_prediction is not None:
        sift_text = str(sift_prediction).lower()
        polyphen_text = str(polyphen_prediction).lower()

        if "deleterious" in sift_text and "benign" in polyphen_text:
            findings.append(
                "SIFT and PolyPhen show discordant computational predictions."
            )
        elif "tolerated" in sift_text and "damaging" in polyphen_text:
            findings.append(
                "SIFT and PolyPhen show discordant computational predictions."
            )
        else:
            findings.append(
                "SIFT and PolyPhen predictions extracted; "
                "no predefined discordance pattern identified."
            )

    result = {
        "agent": "Functional Evidence Agent",
        "status": "evidence_extracted",

        "variant_consequence": get_value("consequence"),
        "impact": get_value("impact"),

        "transcript": {
            "transcript_id": get_value("vep_transcript_id"),
            "amino_acids": get_value("vep_amino_acids"),
            "annotation_status": get_value("vep_annotation_status")
        },

        "sift": {
            "prediction": sift_prediction,
            "score": sift_score
        },

        "polyphen": {
            "prediction": polyphen_prediction,
            "score": polyphen_score
        },

        "findings": findings,
        "evidence_gaps": evidence_gaps,

        "interpretation_limitations": [
            "SIFT and PolyPhen are computational predictions.",
            "Computational predictions are not experimental functional assays.",
            "Prediction discordance is not automatically a clinical classification conflict."
        ],

        "pathogenicity_assigned": False,
        "human_review_required": True
    }

    return result
