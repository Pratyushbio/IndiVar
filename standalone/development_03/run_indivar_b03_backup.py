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
HGVS = "c.5193+15T>A"
TRANSCRIPT = "ENST00000357654"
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
        f'"NM_007294.4(BRCA1):{HGVS}"[Variant]',
        f'BRCA1[gene] AND "{HGVS}"'
    ]
    ids, used = [], []
    for q in queries:
        data = get(base + "/esearch.fcgi", {"db":"clinvar","term":q,"retmode":"json","retmax":20}).json()
        found = data.get("esearchresult", {}).get("idlist", [])
        if found:
            ids.extend(found); used.append(q)
    ids = list(dict.fromkeys(ids))
    return {"status":"records_found" if ids else "no_exact_record_found",
            "search_queries":used or queries, "record_ids":ids}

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
    records, errors = [], []
    for uid in search["record_ids"][:5]:
        try: records.append(parse_clinvar_xml(uid))
        except Exception as e: errors.append({"uid":uid,"error":str(e)})
    # Do not infer a classification from arbitrary XML text.
    classes = []
    for rec in records:
        for entry in rec.get("aggregate_germline_entries", []) + rec.get("clinical_assertions", []):
            d = (entry.get("description") or "").strip()
            if d and d.lower() not in ("not provided", "not specified"):
                classes.append({"classification":d, "review_status":entry.get("review_status"), "uid":rec["uid"]})
    return {"status":search["status"], "search":search, "records":records,
            "classification_assertions":classes, "errors":errors,
            "source":"NCBI ClinVar via E-utilities"}

def retrieve_gnomad(vep):
    # gnomAD GraphQL variant IDs use chromosome-position-ref-alt on GRCh38.
    chrom = str(vep.get("seq_region_name") or "").replace("chr","")
    pos = vep.get("start")
    allele = (vep.get("allele_string") or "").split("/")
    result = {"status":"not_retrieved", "dataset":"gnomad_r4", "variant_id":None,
              "exomes":None, "genomes":None, "error":None}
    if not (chrom and pos and len(allele) == 2):
        result["error"] = "VEP did not provide an unambiguous chromosome, position and allele pair."
        return result
    # VEP allele_string is reported as reference/alternate for this HGVS response.
    variant_id = f"{chrom}-{pos}-{allele[0]}-{allele[1]}"
    query = """query Variant($variantId: String!, $dataset: DatasetId!) {
      variant(variantId: $variantId, dataset: $dataset) {
        variant_id
        genome { ac an af populations { id ac an af } }
        exome { ac an af populations { id ac an af } }
      }
    }"""
    try:
        data = post_json("https://gnomad.broadinstitute.org/api",
                         {"query":query,"variables":{"variantId":variant_id,"dataset":"gnomad_r4"}})
        if data.get("errors"):
            result["status"]="api_error"; result["error"]=data["errors"]
            return result
        v = (data.get("data") or {}).get("variant")
        if not v:
            result["status"]="variant_not_found"; result["variant_id"]=variant_id
            return result
        def simplify(x):
            if not x: return None
            pops = x.get("populations") or []
            sas = next((p for p in pops if p.get("id") in ("sas","ami_sas")), None)
            return {"ac":x.get("ac"),"an":x.get("an"),"af":x.get("af"),
                    "south_asian":sas}
        result.update({"status":"retrieved","variant_id":variant_id,
                       "exomes":simplify(v.get("exome")),"genomes":simplify(v.get("genome"))})
    except Exception as e:
        result["status"]="retrieval_error"; result["error"]=str(e)
    return result

def retrieve_literature():
    # Exact variant and gene-level searches are separate; gene-level papers are not automatically variant-specific.
    base = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    searches = [
        {"query":f'"{HGVS}" AND BRCA1',"kind":"exact_variant"},
        {"query":'BRCA1 AND ("5193+15T>A" OR "c.5193+15")',"kind":"variant_text"},
        {"query":'BRCA1 AND (splicing OR intronic OR "RNA assay")',"kind":"gene_context"}
    ]
    records, statuses = [], []
    seen = set()
    for s in searches:
        try:
            data = get(base, {"query":s["query"],"format":"json","pageSize":50,"resultType":"core"}).json()
            statuses.append({"kind":s["kind"],"query":s["query"],"hit_count":data.get("hitCount",0)})
            for x in data.get("resultList",{}).get("result",[]):
                key=x.get("id") or x.get("doi") or x.get("title")
                if key and key not in seen:
                    seen.add(key)
                    records.append({"search_kind":s["kind"],"title":x.get("title"),
                                    "authorString":x.get("authorString"),"journalTitle":x.get("journalTitle"),
                                    "pubYear":x.get("pubYear"),"pmid":x.get("pmid"),"doi":x.get("doi"),
                                    "isOpenAccess":x.get("isOpenAccess"),"source":x.get("source")})
        except Exception as e:
            statuses.append({"kind":s["kind"],"query":s["query"],"error":str(e)})
    return {"status":"retrieved" if statuses and not all("error" in x for x in statuses) else "retrieval_error",
            "retrieval_performed":True,"searches":statuses,"records":records,
            "variant_specific_records":[x for x in records if x["search_kind"]!="gene_context"],
            "gene_context_records":[x for x in records if x["search_kind"]=="gene_context"],
            "citation_verification_performed":False,
            "note":"Search results are candidate literature records. Full-text relevance and citation verification require review."}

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
    ap=argparse.ArgumentParser(description="Standalone IndiVar evidence investigation for BRCA1 c.5193+15T>A")
    ap.add_argument("--output",default="IndiVar_B03_results")
    ap.add_argument("--legacy-src",default=None,help="Optional path to frozen v0.1.0 src directory.")
    args=ap.parse_args()
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    variant={"gene":GENE,"hgvs":HGVS,"transcript":TRANSCRIPT,"case_id":"B03"}
    retrieval={}
    try:
        retrieval["ensembl_vep"]=retrieve_vep()
    except Exception as e:
        retrieval["ensembl_vep"]={"status":"retrieval_error","error":str(e)}
    try: retrieval["clinvar"]=retrieve_clinvar()
    except Exception as e: retrieval["clinvar"]={"status":"retrieval_error","error":str(e),"records":[],"classification_assertions":[]}
    retrieval["gnomad"]=retrieve_gnomad(retrieval["ensembl_vep"]) if retrieval["ensembl_vep"].get("status")=="retrieved" else {"status":"not_attempted","error":"VEP coordinates unavailable"}
    try: retrieval["europe_pmc"]=retrieve_literature()
    except Exception as e: retrieval["europe_pmc"]={"status":"retrieval_error","retrieval_performed":True,"records":[],"variant_specific_records":[],"gene_context_records":[],"error":str(e)}
    agents={"clinical":clinical_agent(retrieval["clinvar"]),
            "population":population_agent(retrieval["gnomad"]),
            "functional":functional_agent(retrieval["ensembl_vep"]) if retrieval["ensembl_vep"].get("status")=="retrieved" else {"agent":"Functional Evidence Agent","status":"retrieval_error","evidence_gaps":["Ensembl VEP unavailable"]},
            "literature":literature_agent(retrieval["europe_pmc"])}
    synthesis=synthesise(variant,agents)
    bundle={"variant":variant,"run_timestamp_utc":datetime.now(timezone.utc).isoformat(),
            "retrieval":retrieval,"agents":agents,"synthesis":synthesis}
    (out/"evidence.json").write_text(json.dumps(bundle,indent=2,ensure_ascii=False),encoding="utf-8")
    make_report(bundle,out)
    compare_with_legacy(bundle,out,args.legacy_src)
    print("Completed B03 evidence investigation.")
    print("Output directory:",out.resolve())
    print("Files: evidence.json, IndiVar_Standalone_Evidence_Report.md, IndiVar_v0.1.0_Comparison.json")
    print("Clinical:",retrieval["clinvar"].get("status"))
    print("Population:",retrieval["gnomad"].get("status"))
    print("Functional:",retrieval["ensembl_vep"].get("status"))
    print("Literature:",retrieval["europe_pmc"].get("status"))
    print("Human expert review required: YES")

if __name__=="__main__":
    main()
