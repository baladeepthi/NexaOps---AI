from app.services.incident_service import (
    get_incident_by_id,
    get_incidents_by_priority
)
from app.rag_service import search_runbook


def get_incident_details(incident_id: str) -> dict:
    """
    Retrieve incident details using its incident ID.
    """
    incident = get_incident_by_id(incident_id)

    if incident is None:
        return {"error": "Incident not found."}

    return incident


def find_incidents_by_priority(priority: str) -> list:
    """
    Retrieve incidents matching a given priority.
    """
    return get_incidents_by_priority(priority)


def search_runbook_knowledge(query: str) -> list:
    """
    Search the IT runbook for relevant troubleshooting knowledge.
    """
    return search_runbook(query, top_k=2)