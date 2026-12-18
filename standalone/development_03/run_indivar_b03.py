#!/usr/bin/env python3
"""
IndiVar Standalone Evidence Investigation
Fixed demonstration case: BRCA1 c.5193+15T>A (ENST00000357654).

Retrieves evidence independently, runs four evidence-domain agents, synthesises
results, and optionally invokes the frozen IndiVar v0.1.0 pipeline if its source
package and schema are supplied.

This is a research evidence investigation tool, not a clinical classifier.
"""
from __future__ import annotations
import argparse, json, re, sys, time, traceback
from pathlib import Path
from datetime import datetime, timezone
from typing import Any
import requests
import xml.etree.ElementTree as ET

GENE = "BRCA1"
HGVS = ""
TRANSCRIPT = "ENST00000357654"
VARIANT_LABEL = "BRCA_variant"


def validate_variant_input(gene, hgvs, transcript):
    gene = gene.strip().upper()
    hgvs = hgvs.strip()
    transcript = transcript.strip()

    if gene not in ("BRCA1", "BRCA2"):
        raise ValueError("Only BRCA1 and BRCA2 are supported.")
    if not hgvs or not transcript:
        raise ValueError("HGVS and transcript are required.")
    if not re.match(r"^(ENST\d+(\.\d+)?|NM_\d+\.\d+)$", transcript):
        raise ValueError("Enter a valid Ensembl or RefSeq transcript accession.")
    if not re.match(r"^(c|g|n|r|p)\.", hgvs):
        raise ValueError("HGVS must include a sequence type, e.g. c. or g.")

    return gene, hgvs, transcript


def configure_variant(gene, hgvs, transcript):
    global GENE, HGVS, TRANSCRIPT, VARIANT_LABEL
    gene = gene.upper().strip()
    if gene not in ("BRCA1", "BRCA2"):
        raise ValueError("Only BRCA1 and BRCA2 are supported.")
    if not hgvs.strip() or not transcript.strip():
        raise ValueError("HGVS and transcript are required.")
    GENE, HGVS, TRANSCRIPT = gene, hgvs.strip(), transcript.strip()
    VARIANT_LABEL = f"{GENE}_{HGVS.replace(':','_').replace('+','_plus_').replace('>','_')}"
HEADERS = {"User-Agent": "IndiVar-Standalone/1.0 (research evidence retrieval)"}
TIMEOUT = 45

def get(url, params=None, headers=None, retries=3):
    last = None
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, headers={**HEADERS, **(headers or {})}, timeout=TIMEOUT)
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            r.raise_for_status()
            return r
        except Exception as e:
            last = str(e)
            time.sleep(1 + attempt)
    raise RuntimeError(last or "Request failed")

def post_json(url, payload, headers=None, retries=3):
    last = None
    for attempt in range(retries):
        try:
            r = requests.post(url, json=payload, headers={**HEADERS, **(headers or {})}, timeout=TIMEOUT)
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            r.raise_for_status()
            return r.json()
        except Exception as e:
            last = str(e)
            time.sleep(1 + attempt)
    raise RuntimeError(last or "POST request failed")

def retrieve_vep():
    url = f"https://rest.ensembl.org/vep/human/hgvs/{TRANSCRIPT}:{HGVS}"
    r = get(url, headers={"Accept": "application/json"})
    payload = r.json()
    if not payload:
        raise RuntimeError("Ensembl VEP returned an empty response")
    rec = payload[0]
    tx = next((x for x in rec.get("transcript_consequences", []) if x.get("transcript_id") == TRANSCRIPT), None)
    if tx is None:
        tx = next(iter(rec.get("transcript_consequences", [])), {})
    return {
        "status": "retrieved",
        "source": "Ensembl Variant Effect Predictor REST API",
        "url": r.url,
        "input": f"{TRANSCRIPT}:{HGVS}",
        "assembly_name": rec.get("assembly_name"),
        "seq_region_name": rec.get("seq_region_name"),
        "start": rec.get("start"),
        "end": rec.get("end"),
        "allele_string": rec.get("allele_string"),
        "most_severe_consequence": rec.get("most_severe_consequence"),
        "transcript_consequence": tx,
        "transcript_consequence_count": len(rec.get("transcript_consequences", [])),
        "raw": rec
    }


def clinvar_search():
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    queries = [
        f'"{TRANSCRIPT}:{HGVS}"[Variant]',
        f'{GENE}[gene] AND "{HGVS}"',
        f'{GENE}[gene] AND "{TRANSCRIPT}"'
    ]
    ids, used = [], []
    for q in queries:
        try:
            data = get(
                base + "/esearch.fcgi",
                {"db": "clinvar", "term": q, "retmode": "json", "retmax": 20}
            ).json()
            found = data.get("esearchresult", {}).get("idlist", [])
            if found:
                ids.extend(found)
                used.append(q)
            time.sleep(0.4)
        except Exception:
            continue

    ids = list(dict.fromkeys(ids))
    return {
        "status": "records_found" if ids else "no_exact_record_found",
        "search_queries": used or queries,
        "record_ids": ids
    }


def parse_clinvar_xml(uid):
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    r = get(base, {"db":"clinvar","id":uid,"rettype":"vcv","retmode":"xml"})
    root = ET.fromstring(r.text)
    def local(el): return el.tag.split("}")[-1]
    accession = None
    title = None
    aggregate = []
    assertions = []
    for el in root.iter():
        t = local(el)
        if t in ("VariationArchive", "ClinVarSet"):
            accession = el.attrib.get("Accession", accession)
        if t in ("Title", "Name") and el.text and not title:
            title = " ".join(el.text.split())
    # Extract interpretation blocks without assuming a single XML nesting layout.
    for el in root.iter():
        if local(el) in ("GermlineClassification", "ClinicalSignificance"):
            texts = []
            for child in el.iter():
                if child.text and child.text.strip():
                    texts.append(" ".join(child.text.split()))
            blob = " | ".join(dict.fromkeys(texts))
            status = el.attrib.get("ReviewStatus") or el.attrib.get("reviewStatus")
            if not status:
                for child in el.iter():
                    if local(child) == "ReviewStatus" and child.text:
                        status = " ".join(child.text.split())
            desc = None
            for child in el.iter():
                if local(child) == "Description" and child.text:
                    desc = " ".join(child.text.split())
                    break
            item = {"review_status":status, "description":desc, "raw_text":blob}
            (aggregate if local(el) == "GermlineClassification" else assertions).append(item)
    # Extract all textual classification assertions as a fallback, retaining review status.
    if not aggregate and not assertions:
        blob = " ".join(" ".join(root.itertext()).split())
        assertions = [{"review_status":None,"description":None,"raw_text":blob[:5000]}]
    return {"uid":uid, "accession":accession, "title":title,
            "aggregate_germline_entries":aggregate, "clinical_assertions":assertions,
            "xml_http_status":r.status_code, "source_url":r.url}

def retrieve_clinvar():
    search = clinvar_search()
    records, errors, classes = [], [], []

    for uid in search["record_ids"][:5]:
        try:
            response = requests.get(
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                params={"db": "clinvar", "id": uid, "retmode": "json"},
                timeout=30
            )
            response.raise_for_status()
            item = response.json().get("result", {}).get(str(uid))

            if not item:
                errors.append({"uid": uid, "error": "No ESummary record"})
                continue

            germline = item.get("germline_classification") or {}
            description = germline.get("description")

            assertion = {
                "description": description,
                "classification": description,
                "review_status": germline.get("review_status"),
                "last_evaluated": germline.get("last_evaluated")
            }

            record = {
                "uid": uid,
                "accession": item.get("accession_version") or item.get("accession"),
                "title": item.get("title"),
                "clinical_assertions": [assertion],
                "aggregate_germline_entries": [assertion],
                "canonical_spdi": (
                    item.get("variation_set", [{}])[0].get("canonical_spdi")
                    if item.get("variation_set") else None
                ),
                "molecular_consequence": item.get("molecular_consequence_list", [])
            }
            records.append(record)

            if description:
                classes.append({
                    "classification": description,
                    "review_status": germline.get("review_status"),
                    "last_evaluated": germline.get("last_evaluated"),
                    "uid": uid,
                    "accession": record["accession"]
                })

        except Exception as e:
            errors.append({"uid": uid, "error": str(e)})

    return {
        "status": search["status"] if records else "retrieval_error",
        "search": search,
        "records": records,
        "classification_assertions": classes,
        "errors": errors,
        "source": "NCBI ClinVar ESummary"
    }

def retrieve_gnomad(vep):
    result = {
        "status": "not_retrieved",
        "dataset": "gnomad_r4",
        "variant_id": None,
        "exomes": None,
        "genomes": None,
        "error": None,
        "lookup_attempts": []
    }

    if vep.get("assembly_name") != "GRCh38":
        result["status"] = "unsupported_assembly"
        result["error"] = "gnomAD r4 lookup requires GRCh38 coordinates."
        return result

    chrom = str(vep.get("seq_region_name") or "").replace("chr", "")
    pos = vep.get("start")
    alleles = (vep.get("allele_string") or "").split("/")

    if not chrom or not pos or len(alleles) != 2:
        result["status"] = "invalid_variant_coordinates"
        result["error"] = "VEP did not provide a valid chromosome, position and allele pair."
        return result

    # Try both orientations because transcript-oriented HGVS can be
    # opposite to the genomic forward-strand representation.
    candidates = [
        f"{chrom}-{pos}-{alleles[0]}-{alleles[1]}",
        f"{chrom}-{pos}-{alleles[1]}-{alleles[0]}"
    ]
    candidates = list(dict.fromkeys(candidates))

    query = """
    query Variant($variantId: String!, $dataset: DatasetId!) {
      variant(variantId: $variantId, dataset: $dataset) {
        variant_id
        reference_genome
        genome {
          ac an af
          populations { id ac an af }
        }
        exome {
          ac an af
          populations { id ac an af }
        }
      }
    }
    """

    for variant_id in candidates:
        try:
            data = post_json(
                "https://gnomad.broadinstitute.org/api",
                {
                    "query": query,
                    "variables": {
                        "variantId": variant_id,
                        "dataset": "gnomad_r4"
                    }
                }
            )

            if data.get("errors"):
                messages = "; ".join(
                    str(e.get("message", e)) for e in data["errors"]
                )
                result["lookup_attempts"].append({
                    "variant_id": variant_id,
                    "message": messages
                })
                if "variant not found" in messages.lower():
                    continue
                result["status"] = "api_error"
                result["error"] = messages
                return result

            variant = (data.get("data") or {}).get("variant")
            if not variant:
                result["lookup_attempts"].append({
                    "variant_id": variant_id,
                    "message": "No variant returned"
                })
                continue

            def simplify(dataset_record):
                if not dataset_record:
                    return None
                populations = dataset_record.get("populations") or []
                south_asian = next(
                    (x for x in populations if x.get("id") == "sas"),
                    None
                )
                return {
                    "ac": dataset_record.get("ac"),
                    "an": dataset_record.get("an"),
                    "af": dataset_record.get("af"),
                    "south_asian": south_asian
                }

            result.update({
                "status": "retrieved",
                "variant_id": variant.get("variant_id") or variant_id,
                "reference_genome": variant.get("reference_genome"),
                "exomes": simplify(variant.get("exome")),
                "genomes": simplify(variant.get("genome")),
                "error": None
            })
            return result

        except Exception as e:
            result["lookup_attempts"].append({
                "variant_id": variant_id,
                "message": str(e)
            })

    result["status"] = "variant_not_found"
    result["error"] = (
        "No matching variant was returned by gnomAD r4 for the tested "
        "allele representations. This does not mean allele frequency is zero."
    )
    return result

def retrieve_literature():
    base = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    searches = [
        {"query": f'"{HGVS}" AND {GENE}', "kind": "exact_variant"},
        {"query": f'"{HGVS}" AND "{TRANSCRIPT}"', "kind": "transcript_variant"},
        {"query": f'{GENE} AND (splicing OR intronic OR "RNA assay")',
         "kind": "gene_context"}
    ]
    records, statuses, seen = [], [], set()

    for search in searches:
        try:
            data = get(base, {
                "query": search["query"],
                "format": "json",
                "pageSize": 50,
                "resultType": "core"
            }).json()

            statuses.append({
                "kind": search["kind"],
                "query": search["query"],
                "hit_count": data.get("hitCount", 0)
            })

            for item in data.get("resultList", {}).get("result", []):
                key = item.get("id") or item.get("doi") or item.get("title")
                if key and key not in seen:
                    seen.add(key)
                    records.append({
                        "search_kind": search["kind"],
                        "title": item.get("title"),
                        "authorString": item.get("authorString"),
                        "journalTitle": item.get("journalTitle"),
                        "pubYear": item.get("pubYear"),
                        "pmid": item.get("pmid"),
                        "doi": item.get("doi"),
                        "isOpenAccess": item.get("isOpenAccess"),
                        "source": item.get("source")
                    })
        except Exception as e:
            statuses.append({
                "kind": search["kind"],
                "query": search["query"],
                "error": str(e)
            })

    exact = [r for r in records if r["search_kind"] != "gene_context"]
    context = [r for r in records if r["search_kind"] == "gene_context"]

    return {
        "status": "retrieved" if statuses else "retrieval_error",
        "search_statuses": statuses,
        "records": records,
        "variant_specific_records": exact,
        "gene_context_records": context
    }


def clinical_agent(clin):
    findings, gaps = [], []
    assertions = clin.get("classification_assertions",[])
    if assertions:
        findings.append("ClinVar returned classification assertions; review status is retained per assertion.")
    else: gaps.append("No parsable ClinVar classification assertion was retrieved.")
    return {"agent":"Clinical Evidence Agent","status":clin.get("status"),
            "records":clin.get("records",[]),"classification_assertions":assertions,
            "findings":findings,"evidence_gaps":gaps,
            "human_review_required":True,"pathogenicity_assigned":False}

def population_agent(pop):
    gaps=[]
    if pop.get("status")!="retrieved": gaps.append("gnomAD population frequencies unavailable or variant not found.")
    if pop.get("status")=="retrieved":
        for cohort in ("exomes","genomes"):
            if pop.get(cohort) is None: gaps.append(f"gnomAD {cohort} dataset unavailable for this variant.")
    return {"agent":"Population Evidence Agent","status":pop.get("status"),
            "gnomad":pop,"genomeindia":{"status":"not_configured","allele_frequency":None},
            "findings":["gnomAD frequencies are population observations, not pathogenicity classifications."],
            "evidence_gaps":gaps,"human_review_required":True}

def functional_agent(vep):
    tx=vep.get("transcript_consequence") or {}
    sift=tx.get("sift_prediction"); poly=tx.get("polyphen_prediction")
    gaps=[]
    if sift is None: gaps.append("SIFT prediction unavailable for the selected transcript/consequence.")
    if poly is None: gaps.append("PolyPhen prediction unavailable for the selected transcript/consequence.")
    return {"agent":"Functional Evidence Agent","status":vep.get("status"),
            "consequence_terms":tx.get("consequence_terms",[]),
            "impact":tx.get("impact"),"transcript_id":tx.get("transcript_id"),
            "hgvsc":tx.get("hgvsc"),"hgvsp":tx.get("hgvsp"),
            "protein_start":tx.get("protein_start"),"amino_acids":tx.get("amino_acids"),
            "sift_prediction":sift,"sift_score":tx.get("sift_score"),
            "polyphen_prediction":poly,"polyphen_score":tx.get("polyphen_score"),
            "spliceai":None,"experimental_functional_evidence":"not retrieved",
            "findings":["Ensembl VEP annotation is computational annotation, not an experimental functional assay."],
            "evidence_gaps":gaps+["SpliceAI and independent experimental assay retrieval are not integrated in this version."],
            "human_review_required":True}

def literature_agent(lit):
    exact=lit.get("variant_specific_records",[])
    gene=lit.get("gene_context_records",[])
    gaps=[]
    if not exact: gaps.append("No exact-variant literature record found by the configured searches.")
    if not gene: gaps.append("No gene-context literature record found by the configured searches.")
    return {"agent":"Literature Evidence Agent","status":lit.get("status"),
            "retrieval_performed":lit.get("retrieval_performed"),
            "variant_specific_records":exact,"gene_context_records":gene,
            "citation_verification_performed":False,"evidence_gaps":gaps,
            "human_review_required":True}

def synthesise(variant, agents):
    gaps={k:v.get("evidence_gaps",[]) for k,v in agents.items()}
    return {"agent":"Evidence Synthesis Agent","status":"synthesis_completed",
            "variant":variant,"module_status":{k:v.get("status") for k,v in agents.items()},
            "clinical_evidence":agents["clinical"],"population_evidence":agents["population"],
            "functional_evidence":agents["functional"],"literature_evidence":agents["literature"],
            "evidence_gaps_by_module":gaps,
            "evidence_conflicts":[],"interpretation":{
                "clinical_classification_assigned":False,"pathogenicity_assigned":False,
                "human_review_required":True},
            "limitations":["No pathogenicity classification is assigned.",
                "Population frequency is not clinical evidence of pathogenicity.",
                "VEP predictions are not experimental functional assays.",
                "Literature search hits require full-text relevance review.",
                "GenomeIndia is not integrated; South Asian gnomAD is not India-specific."]}

def make_report(bundle, out):
    v=bundle["variant"]; a=bundle["agents"]; s=bundle["synthesis"]
    lines=["# IndiVar Standalone Evidence Investigation",
           f"- Gene: {v['gene']}",f"- HGVS: {v['hgvs']}",f"- Transcript: {v['transcript']}",
           f"- Run date (UTC): {bundle['run_timestamp_utc']}","",
           "## 1. Clinical evidence"]
    for x in a["clinical"]["classification_assertions"]:
        lines.append(f"- {x.get('classification')} | review: {x.get('review_status')} | ClinVar UID: {x.get('uid')}")
    if not a["clinical"]["classification_assertions"]: lines.append("- No parsable classification assertion retrieved.")
    lines += ["","## 2. Population evidence",f"- gnomAD status: {a['population']['status']}",
              f"- Variant ID: {a['population']['gnomad'].get('variant_id')}"]
    for cohort in ("exomes","genomes"):
        d=a["population"]["gnomad"].get(cohort)
        lines.append(f"- {cohort}: {json.dumps(d,ensure_ascii=False) if d else 'Unavailable'}")
    lines += ["- GenomeIndia: not configured (no data supplied).","","## 3. Functional evidence"]
    f=a["functional"]
    for k in ("consequence_terms","impact","transcript_id","hgvsc","hgvsp","sift_prediction","sift_score","polyphen_prediction","polyphen_score"):
        lines.append(f"- {k}: {f.get(k)}")
    lines += ["- Experimental functional evidence: not retrieved.","","## 4. Literature evidence"]
    lit=a["literature"]
    lines.append(f"- Candidate records retrieved: {len(lit['variant_specific_records'])+len(lit['gene_context_records'])}")
    for x in lit["variant_specific_records"][:20]:
        lines.append(f"- {x.get('title')} ({x.get('pubYear')}); PMID: {x.get('pmid')}; DOI: {x.get('doi')}")
    lines.append("Gene-context papers are listed separately in evidence.json; they are not assumed to study this exact variant.")
    lines += ["","## 5. Evidence gaps"]
    for mod, gaps in s["evidence_gaps_by_module"].items():
        lines.append(f"### {mod.title()}")
        lines += [f"- {g}" for g in gaps] or ["- None recorded by this module."]
    lines += ["","## 6. Interpretation","- Clinical classification assigned: No",
              "- Pathogenicity assigned: No","- Human expert review required: Yes",
              "","## 7. Provenance"]
    for src in bundle["retrieval"].items():
        lines.append(f"- {src[0]}: {src[1].get('source',src[1].get('status','recorded')) if isinstance(src[1],dict) else 'recorded'}")
    lines += ["","## 8. Limitations"]+[f"- {x}" for x in s["limitations"]]
    lines += ["","This report is a research evidence investigation, not a clinical diagnosis or independent pathogenicity classification."]
    (out/"IndiVar_Standalone_Evidence_Report.md").write_text("\n".join(lines),encoding="utf-8")

def compare_with_legacy(bundle, out, legacy_src=None):
    comparison={"variant":bundle["variant"],"comparison_type":"capability and output comparison",
        "baseline":"Frozen IndiVar v0.1.0: deterministic agents consume a supplied evidence snapshot; external retrieval is not initiated by the agents.",
        "standalone":"This runner retrieves ClinVar, Ensembl VEP, gnomAD and Europe PMC candidate records before running domain agents.",
        "domains":{
            "clinical":{"v0.1.0":"Consumes supplied ClinVar-related fields; no agent-initiated retrieval.","standalone":"NCBI ClinVar retrieval and assertion extraction."},
            "population":{"v0.1.0":"Consumes supplied GenomeIndia/gnomAD fields.","standalone":"Attempts gnomAD exome/genome global and South Asian frequency retrieval; GenomeIndia remains optional."},
            "functional":{"v0.1.0":"Consumes supplied VEP/SIFT/PolyPhen fields.","standalone":"Retrieves Ensembl VEP transcript annotation; no experimental assay or SpliceAI integration yet."},
            "literature":{"v0.1.0":"Accepts supplied literature records; retrieval not performed in reviewed runs.","standalone":"Queries Europe PMC and separates exact-variant from gene-context records."}},
        "legacy_pipeline_execution":"not_run",
        "reason":"The frozen v0.1.0 source package is not bundled here. Place its unchanged src/indivar directory on PYTHONPATH and run with --legacy-src to enable the optional baseline execution.",
        "important":"This is a transparent capability comparison, not a head-to-head performance validation. Do not interpret it as proof that the standalone system is more accurate."}
    if legacy_src:
        sys.path.insert(0,str(Path(legacy_src).resolve()))
        try:
            from indivar.agent_pipeline import run_indivar_agent_pipeline
            comparison["legacy_pipeline_import"]="successful"
            comparison["legacy_pipeline_execution"]="not_run: legacy evidence schema/template must be supplied and mapped for this variant."
        except Exception as e:
            comparison["legacy_pipeline_import"]="failed"
            comparison["legacy_pipeline_error"]=str(e)
    (out/"IndiVar_v0.1.0_Comparison.json").write_text(json.dumps(comparison,indent=2),encoding="utf-8")
    return comparison


def main():
    ap = argparse.ArgumentParser(
        description="IndiVar BRCA1/BRCA2 variant evidence investigation"
    )
    ap.add_argument("--gene", required=True, choices=["BRCA1", "BRCA2"])
    ap.add_argument("--hgvs", required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--output", default="IndiVar_results")
    ap.add_argument("--legacy-src", default=None)
    args = ap.parse_args()

    args.gene, args.hgvs, args.transcript = validate_variant_input(args.gene, args.hgvs, args.transcript)
    configure_variant(args.gene, args.hgvs, args.transcript)

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    variant = {
        "gene": GENE,
        "hgvs": HGVS,
        "transcript": TRANSCRIPT,
        "case_id": VARIANT_LABEL
    }

    retrieval = {}

    try:
        retrieval["ensembl_vep"] = retrieve_vep()
    except Exception as e:
        retrieval["ensembl_vep"] = {"status": "retrieval_error", "error": str(e)}

    try:
        retrieval["clinvar"] = retrieve_clinvar()
    except Exception as e:
        retrieval["clinvar"] = {
            "status": "retrieval_error", "error": str(e),
            "records": [], "classification_assertions": []
        }

    retrieval["gnomad"] = (
        retrieve_gnomad(retrieval["ensembl_vep"])
        if retrieval["ensembl_vep"].get("status") == "retrieved"
        else {"status": "not_attempted", "error": "VEP coordinates unavailable"}
    )

    try:
        retrieval["europe_pmc"] = retrieve_literature()
    except Exception as e:
        retrieval["europe_pmc"] = {
            "status": "retrieval_error", "retrieval_performed": True,
            "records": [], "variant_specific_records": [],
            "gene_context_records": [], "error": str(e)
        }

    agents = {
        "clinical": clinical_agent(retrieval["clinvar"]),
        "population": population_agent(retrieval["gnomad"]),
        "functional": (
            functional_agent(retrieval["ensembl_vep"])
            if retrieval["ensembl_vep"].get("status") == "retrieved"
            else {"agent": "Functional Evidence Agent",
                  "status": "retrieval_error",
                  "evidence_gaps": ["Ensembl VEP unavailable"]}
        ),
        "literature": literature_agent(retrieval["europe_pmc"])
    }

    synthesis = synthesise(variant, agents)
    bundle = {
        "variant": variant,
        "run_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "retrieval": retrieval,
        "agents": agents,
        "synthesis": synthesis
    }

    (out / "evidence.json").write_text(
        json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    make_report(bundle, out)
    compare_with_legacy(bundle, out, args.legacy_src)

    print("Completed IndiVar variant evidence investigation.")
    print("Variant:", GENE, HGVS, TRANSCRIPT)
    print("Output directory:", out.resolve())
    print("Clinical:", retrieval["clinvar"].get("status"))
    print("Population:", retrieval["gnomad"].get("status"))
    print("Functional:", retrieval["ensembl_vep"].get("status"))
    print("Literature:", retrieval["europe_pmc"].get("status"))
    print("Human expert review required: YES")


if __name__=="__main__":
    main()
