from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app

client = TestClient(app)


def test_ml_prediction_endpoint():
    with patch(
        "app.ml_router.predict_incident_priority",
        return_value="High",
    ):
        response = client.post(
            "/ml/predict-priority",
            json={
                "title": "Network outage",
                "description": "Production network is unavailable",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["message"] == "Incident priority predicted successfully"
    assert data["data"]["predicted_priority"] == "High"


def test_torch_prediction_endpoint():
    mock_result = {
        "predicted_priority": "High",
        "probabilities": {
            "High": 0.95,
            "Low": 0.02,
            "Medium": 0.03,
        },
    }

    with patch(
        "app.torch_router.predict_deep_learning_priority",
        return_value=mock_result,
    ):
        response = client.post(
            "/torch/predict-priority",
            json={
                "title": "Network outage",
                "description": "Production network is unavailable",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["data"]["predicted_priority"] == "High"
    assert data["data"]["probabilities"]["High"] == 0.95


def test_agent_investigation_endpoint():
    mock_result = {
        "incident_id": "INC001",
        "report_status": "Completed",
        "incident_details": {
            "title": "Login issue",
            "priority": "High",
        },
        "agent_decision": {
            "action": "Investigate",
        },
        "decision_reason": "High-priority incident requires investigation.",
        "evidence": [
            "Incident details retrieved successfully."
        ],
        "escalation_recommendation": "Escalate to the support team.",
        "summary": "Investigation completed successfully.",
    }

    with patch(
        "app.services.incident_agent.run_incident_investigation",
        return_value=mock_result,
    ):
        response = client.get(
            "/incidents/INC001/investigate-agent"
        )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["data"]["incident_id"] == "INC001"
    assert data["data"]["report_status"] == "Completed"
    assert data["data"]["agent_decision"]["action"] == "Investigate"


def test_agent_investigation_not_found():
    with patch(
        "app.services.incident_agent.run_incident_investigation",
        return_value={"error": "Incident not found"},
    ):
        response = client.get(
            "/incidents/INC999/investigate-agent"
        )

    assert response.status_code == 404

    data = response.json()

    assert data["success"] is False
    assert data["message"] == "Incident not found"
    assert data["data"] is None