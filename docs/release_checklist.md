# IndiVar: GitHub Publication and Data Governance Checklist

## A. Software readiness

- [x] Core Python modules created.
- [x] Evidence loading and validation implemented.
- [x] Deterministic evidence interpretation implemented.
- [x] Clinical Evidence Agent implemented and tested.
- [x] Population Evidence Agent implemented and tested.
- [x] Functional Evidence Agent implemented and tested.
- [x] Evidence-layer router implemented.
- [x] Literature evidence organisation module implemented.
- [x] Evidence synthesis implemented.
- [x] Provenance tracking implemented.
- [x] Integrated evidence-agent pipeline implemented.
- [x] Agent evidence report generator implemented.
- [x] Complete automated test suite passed: 32/32.
- [x] README created and updated.
- [x] Architecture documentation updated.
- [x] Methodology documentation updated.
- [x] requirements.txt created.
- [x] .gitignore created.
- [ ] Add software version and release history.
- [ ] Test installation in a fresh Python environment.

## B. Data governance

- [ ] Verify GenomeIndia data access and redistribution conditions.
- [ ] Verify permissions for derived GenomeIndia records.
- [ ] Review ClinVar data attribution and usage requirements.
- [ ] Review gnomAD data attribution and usage requirements.
- [ ] Confirm whether the example JSON can be publicly redistributed.
- [ ] Replace restricted example records with permitted synthetic data if required.
- [ ] Document source versions and access dates.
- [ ] Ensure no credentials, private records or personal identifiers exist.

## C. Scientific and technical review

- [ ] Verify variant identity and reference assembly.
- [ ] Verify transcript and protein nomenclature.
- [ ] Verify BRCA1 domain mapping against the reference protein.
- [ ] Review clinical annotation provenance.
- [ ] Distinguish clinical conflicts from computational prediction discordance.
- [ ] Confirm missing evidence is not treated as zero.
- [ ] Review report wording for clinical overinterpretation.
- [ ] Obtain expert review of representative variant reports.
- [ ] Perform independent validation using published variant datasets.

## D. Open-source publication

- [ ] Confirm software ownership and institutional requirements.
- [ ] Select an appropriate software licence.
- [ ] Add LICENSE file after ownership and licence review.
- [ ] Add citation information if appropriate.
- [ ] Finalise public example data.
- [ ] Create Git repository.
- [ ] Review all files before the first public commit.
- [ ] Publish repository.
- [ ] Verify installation and tests from a clean clone.
- [ ] Prepare and publish v0.1.0 release.

## E. Planned AI enhancement

- [x] Deterministic Clinical Evidence Agent prototype.
- [x] Deterministic Population Evidence Agent prototype.
- [x] Deterministic Functional Evidence Agent prototype.
- [x] Literature evidence organisation module.
- [x] Evidence synthesis and provenance modules.
- [ ] Automated external evidence retrieval.
- [ ] Literature retrieval and citation verification.
- [ ] Retrieval-augmented generation (RAG).
- [ ] LLM-assisted evidence reasoning.
- [ ] LangGraph orchestration.
- [ ] Advanced agent state management and failure handling.
- [ ] Interactive human-in-the-loop review.

## Release policy

The repository must not be made public until data-sharing permissions,
software ownership and the contents of the example evidence file have
been reviewed.

The current prototype includes deterministic evidence agents and an
integrated evidence-investigation workflow. The 32 passing software tests
establish implementation behaviour, not independent biological validity,
clinical diagnostic accuracy or clinical utility.

External retrieval, RAG, LLM-based reasoning and LangGraph orchestration
are planned enhancements.
