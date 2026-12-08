"""Health information: openFDA drug labels / adverse events, ClinicalTrials.gov."""

from __future__ import annotations

from typing import Any

from agentkit.tools._http import ToolError, get_json, truncate

DISCLAIMER = "Informational only - not medical advice. Consult a qualified clinician."


def get_drug_label(drug_name: str) -> dict[str, Any]:
    """Get FDA drug label sections (indications, dosage, warnings, interactions) for a drug.

    Args:
        drug_name: Brand or generic name, e.g. "ibuprofen" or "Lipitor".
    """
    q = f'openfda.generic_name:"{drug_name}"+openfda.brand_name:"{drug_name}"'
    data = get_json("https://api.fda.gov/drug/label.json", params={"search": q, "limit": 1})
    results = data.get("results") or []
    if not results:
        raise ToolError(f"No FDA label found for {drug_name!r}")
    label = results[0]

    def section(key: str) -> str | None:
        value = label.get(key)
        return truncate(" ".join(value), 1200) if value else None

    openfda = label.get("openfda", {})
    return {"brand_names": openfda.get("brand_name", [])[:3], "generic_names": openfda.get("generic_name", [])[:3],
            "manufacturer": (openfda.get("manufacturer_name") or [None])[0],
            "indications": section("indications_and_usage"), "dosage": section("dosage_and_administration"),
            "warnings": section("warnings") or section("warnings_and_cautions"),
            "boxed_warning": section("boxed_warning"), "drug_interactions": section("drug_interactions"),
            "disclaimer": DISCLAIMER}


def top_adverse_reactions(drug_name: str, limit: int = 10) -> dict[str, Any]:
    """Most frequently reported adverse reactions for a drug in the FDA FAERS database.

    Args:
        drug_name: Generic drug name, e.g. "metformin".
        limit: Number of reactions (1-25).
    """
    data = get_json("https://api.fda.gov/drug/event.json", params={
        "search": f'patient.drug.openfda.generic_name:"{drug_name}"',
        "count": "patient.reaction.reactionmeddrapt.exact", "limit": max(1, min(limit, 25)),
    })
    return {"drug": drug_name, "reactions": [{"reaction": r["term"], "reports": r["count"]}
                                              for r in data.get("results", [])],
            "note": "Counts of voluntary reports; they do not prove causation.", "disclaimer": DISCLAIMER}


def search_clinical_trials(condition: str, status: str = "RECRUITING", location: str = "",
                           limit: int = 5) -> list[dict[str, Any]]:
    """Search ClinicalTrials.gov for studies on a condition.

    Args:
        condition: Disease or condition, e.g. "type 2 diabetes".
        status: Overall status filter: RECRUITING, NOT_YET_RECRUITING, COMPLETED, ACTIVE_NOT_RECRUITING.
        location: Optional location text, e.g. "India" or "Boston".
        limit: Maximum number of studies (1-20).
    """
    data = get_json("https://clinicaltrials.gov/api/v2/studies", params={
        "query.cond": condition, "query.locn": location or None, "filter.overallStatus": status,
        "pageSize": max(1, min(limit, 20)), "format": "json",
    })
    out = []
    for s in data.get("studies", []):
        p = s.get("protocolSection", {})
        ident, stat = p.get("identificationModule", {}), p.get("statusModule", {})
        design = p.get("designModule", {})
        locations = p.get("contactsLocationsModule", {}).get("locations", [])
        out.append({"nct_id": ident.get("nctId"), "title": ident.get("briefTitle"),
                    "status": stat.get("overallStatus"), "phase": design.get("phases"),
                    "start": (stat.get("startDateStruct") or {}).get("date"),
                    "sponsor": p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name"),
                    "locations": sorted({loc.get("country") for loc in locations if loc.get("country")})[:6],
                    "url": f"https://clinicaltrials.gov/study/{ident.get('nctId')}"})
    return out
