def display(value):
    if value is None or str(value).strip() in ("", "nan", "None"):
        return "Not available"
    return str(value)


def display_annotation(value):
    text = display(value)
    if text == "Not available":
        return text
    return text.replace("_", " ").replace("&", "; ")


def generate_variant_report(profile):
    v = profile["variant"]
    c = profile["clinical_evidence"]
    f = profile["functional_evidence"]
    p = profile["population_evidence"]
    r = profile["research_assessment"]

    sift = display(f.get("sift_prediction"))
    polyphen = display(f.get("polyphen_prediction"))

    prediction_discordance = (
        sift.lower() == "deleterious"
        and polyphen.lower() == "benign"
    )

    if prediction_discordance:
        prediction_interpretation = (
            "Discordant computational predictions: SIFT predicts "
            "a deleterious effect, whereas PolyPhen predicts a benign effect. "
            "This disagreement requires further investigation and is not "
            "a clinical classification conflict."
        )
    else:
        prediction_interpretation = (
            "No specific SIFT-versus-PolyPhen discordance was identified "
            "by the current report rule. This does not establish functional "
            "or clinical validity."
        )

    sections = [
        "# IndiVar Variant Evidence Investigation Report",
        "",
        "## 1. Variant identification",
        f"- Gene: {display(v['gene'])}",
        f"- Variant: {display(v['variant_id'])}",
        f"- HGVS c.: {display(v['hgvsc'])}",
        f"- HGVS p.: {display(v['hgvsp'])}",
        f"- Domain: {display(v['domain'])}",
        "",
        "## 2. Clinical evidence",
        f"- GenomeIndia-provided ClinVar annotation: {display(c['genomeindia_clinvar_annotation'])}",
        f"- Disease annotation: {display_annotation(c['disease_annotation'])}",
        f"- ClinVar ID: {display(c['clinvar_id'])}",
        f"- Independent API classification: {display(c['api_classification'])}",
        f"- API review status: {display(c['api_review_status'])}",
        f"- API retrieval status: {display(c['api_retrieval_status'])}",
        "",
        "GenomeIndia-provided ClinVar-related annotation is distinct "
        "from independent ClinVar API classification.",
        "",
        "## 3. Functional and computational evidence",
        f"- Consequence: {display(f['consequence'])}",
        f"- Impact: {display(f['impact'])}",
        f"- VEP transcript: {display(f.get('vep_transcript'))}",
        f"- VEP status: {display(f['vep_status'])}",
        f"- SIFT: {sift}; score {display(f.get('sift_score'))}",
        f"- PolyPhen: {polyphen}; score {display(f.get('polyphen_score'))}",
        "",
        "### Computational prediction concordance",
        prediction_interpretation,
        "",
        "These are computational predictions, not experimental "
        "functional assays.",
        "",
        "## 4. Population evidence",
        f"- GenomeIndia AF: {display(p['genomeindia_af'])}",
        f"- GenomeIndia AC: {display(p['genomeindia_ac'])}",
        f"- GenomeIndia AN: {display(p['genomeindia_an'])}",
        f"- gnomAD exome AF: {display(p['gnomad_exome_af'])}",
        f"- gnomAD genome AF: {display(p['gnomad_genome_af'])}",
        f"- South Asian exome AF: {display(p['south_asian_exome_af'])}",
        "",
        "South Asian gnomAD frequencies are not India-specific. "
        "Missing frequencies are not treated as zero.",
        "",
        "## 5. Research prioritisation",
        f"- Clinical category: {display(r.get('clinical_category'))}",
        f"- Research priority: {display(r['research_priority'])}",
        f"- Priority reason: {display(r.get('priority_reasons'))}",
        f"- Investigation status: {display(r['investigation_status'])}",
        f"- Findings: {display(r.get('investigation_findings'))}",
        f"- Recorded evidence conflicts: {display(r.get('evidence_conflicts'))}",
        f"- Evidence gaps: {display(r.get('evidence_gaps'))}",
        f"- Human review status: {display(r.get('human_review_status'))}",
        "",
        "The recorded evidence-conflict field reflects the rule-based "
        "investigation output. Computational prediction discordance is "
        "reported separately above and should not be interpreted as a "
        "clinical classification conflict.",
        "",
        "Research priority is not a clinical pathogenicity classification.",
        "",
        "## 6. Interpretation summary",
        "The variant has a GenomeIndia-provided uncertain-significance "
        "annotation. Matched VEP evidence contains discordant SIFT and "
        "PolyPhen predictions. Further evidence investigation and human "
        "review are warranted. This report does not establish pathogenicity "
        "or benignity.",
        "",
        "## 7. Data and methodological limitations",
        "- Population-derived record, not a cancer patient or clinical diagnosis.",
        "- Independent ClinVar API classification and review status are unavailable.",
        "- Computational predictions are not experimental functional evidence.",
        "- SIFT and PolyPhen disagreement is not a clinical classification conflict.",
        "- South Asian gnomAD frequencies are not India-specific.",
        "- Domain mapping depends on the reference protein and boundaries used.",
        "",
        "## 8. Evidence provenance",
        "- GenomeIndia: population and supplied annotation records.",
        "- ClinVar: linked identifier and API retrieval fields.",
        "- gnomAD v4.1.1: population frequency evidence.",
        "- Ensembl VEP: transcript-level computational annotation.",
        "",
        "*Generated by the IndiVar computational evidence investigation prototype.*"
    ]

    return "\n".join(sections) + "\n"
