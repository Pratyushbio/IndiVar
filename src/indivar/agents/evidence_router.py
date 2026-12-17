
"""Evidence-layer router for IndiVar agents."""

EXPECTED_LAYERS = {
    "clinical": "BRCA1_GenomeIndia_ClinVar_integrated.csv",
    "population": "BRCA1_Integrated_Population_Evidence.csv",
    "functional": "BRCA1_Integrated_Functional_Evidence.csv",
    "domain": "BRCA1_Domain_Mapped_Evidence.csv",
}


def get_evidence_layer(evidence, agent_name):
    """
    Retrieve the designated evidence record for an agent.

    Parameters
    ----------
    evidence : dict
        Complete IndiVar evidence JSON.
    agent_name : str
        One of clinical, population, functional, domain.

    Returns
    -------
    dict
        The single evidence record for the requested layer.
    """

    agent_name = agent_name.strip().lower()

    if agent_name not in EXPECTED_LAYERS:
        raise ValueError(
            f"Unknown agent: {agent_name}. "
            f"Supported agents: {list(EXPECTED_LAYERS)}"
        )

    layer_name = EXPECTED_LAYERS[agent_name]

    evidence_records = evidence.get("evidence_records", {})

    if layer_name not in evidence_records:
        raise KeyError(
            f"Required evidence layer missing: {layer_name}"
        )

    records = evidence_records[layer_name]

    if not isinstance(records, list) or len(records) != 1:
        raise ValueError(
            f"Expected exactly one record in {layer_name}; "
            f"found {len(records) if isinstance(records, list) else 'invalid data'}"
        )

    return records[0]
