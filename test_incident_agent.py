from unittest.mock import patch

from app.services.incident_agent import (
    decide_incident_tool,
    validate_agent_decision,
    execute_decision,
    investigate_with_decision
)



def test_high_priority_incident():
    incident = {
        "incident_id": "INC001",
        "title": "Login issue",
        "priority": "High",
        "status": "Open"
    }

    decision = decide_incident_tool(incident)

    assert decision["tool"] == "find_incidents_by_priority"
    assert decision["priority"] == "High"


def test_database_incident():
    incident = {
        "incident_id": "INC002",
        "title": "Database connection issue",
        "priority": "Medium",
        "status": "In Progress"
    }

    decision = decide_incident_tool(incident)

    assert decision["tool"] == "search_runbook_knowledge"
    assert decision["query"] == "Database connection troubleshooting steps"


def test_login_incident():
    incident = {
        "incident_id": "INC003",
        "title": "Login authentication failure",
        "priority": "Low",
        "status": "Open"
    }

    decision = decide_incident_tool(incident)

    assert decision["tool"] == "search_runbook_knowledge"
    assert decision["query"] == "Login and authentication troubleshooting steps"

def test_valid_database_decision():
    decision = {
        "tool": "search_runbook_knowledge",
        "query": "Database troubleshooting"
    }

    assert validate_agent_decision(decision) is True


def test_missing_required_argument():
    decision = {
        "tool": "search_runbook_knowledge"
    }

    assert validate_agent_decision(decision) is False


def test_unknown_tool():
    decision = {
        "tool": "delete_database"
    }

    assert validate_agent_decision(decision) is False

def test_execute_decision_success():
    incident = {
        "incident_id": "INC002",
        "title": "Database connection issue",
        "priority": "Medium",
        "status": "In Progress"
    }

    mock_result = [
        {
            "chunk_id": 2,
            "text": "Check database service health."
        }
    ]

    with patch(
        "app.services.incident_agent.execute_agent_tool",
        return_value=mock_result
    ) as mock_tool:

        result = execute_decision(incident)

    assert result["success"] is True
    assert result["decision"]["tool"] == "search_runbook_knowledge"
    assert result["tool_result"] == mock_result
    mock_tool.assert_called_once()

def test_execute_decision_failure():
    incident = {
        "incident_id": "INC002",
        "title": "Database connection issue",
        "priority": "Medium",
        "status": "In Progress"
    }

    with patch(
        "app.services.incident_agent.execute_agent_tool",
        side_effect=Exception("Runbook service unavailable")
    ):
        result = execute_decision(incident)

    assert result["success"] is False
    assert result["tool_result"] is None
    assert result["error"] == "Runbook service unavailable"

def generate_investigation_report(
    investigation_result: dict
) -> dict:

    incident = investigation_result["incident"]
    tool_result = investigation_result["tool_result"]

    if not investigation_result["execution_success"]:
        return {
            "incident_id": incident["incident_id"],
            "report_status": "Failed",
            "summary": "Incident investigation could not be completed.",
            "error": investigation_result["execution_error"]
        }

    if isinstance(tool_result, list):
        evidence = [
            {
                "source": item.get("source"),
                "chunk_id": item.get("chunk_id"),
                "similarity_score": item.get("similarity_score"),
                "content": item.get("text")
            }
            for item in tool_result
        ]
    else:
        evidence = tool_result

    return {
        "incident_id": incident["incident_id"],
        "report_status": "Completed",
        "incident_details": incident,
        "agent_decision": investigation_result["agent_decision"],
        "decision_reason": investigation_result["decision_reason"],
        "evidence": evidence,
        "escalation_recommendation": investigation_result[
            "escalation_recommendation"
        ]
    }
def run_incident_investigation(incident_id: str) -> dict:
    investigation_result = investigate_with_decision(incident_id)

    if "error" in investigation_result:
        return investigation_result

    report = generate_investigation_report(
        investigation_result
    )

    return report