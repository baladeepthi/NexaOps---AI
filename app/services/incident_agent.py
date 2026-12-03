from app.services.incident_service import get_incident_by_id
from app.rag_service import generate_answer, client, GEMINI_MODEL
from google.genai import types
from app.services.priority_prediction import predict_incident_priority

from app.services.agent_tool import (
    get_incident_details,
    find_incidents_by_priority,
    search_runbook_knowledge
)
incident_tools = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_incident_details",
                description="Retrieve incident details using an incident ID.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "incident_id": types.Schema(
                            type=types.Type.STRING,
                            description="Unique incident ID, such as INC002."
                        )
                    },
                    required=["incident_id"]
                )
            ),
            types.FunctionDeclaration(
                name="find_incidents_by_priority",
                description="Find incidents based on priority.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "priority": types.Schema(
                            type=types.Type.STRING,
                            description="Incident priority: High, Medium, or Low."
                        )
                    },
                    required=["priority"]
                )
            ),
            types.FunctionDeclaration(
                name="search_runbook_knowledge",
                description="Search the IT runbook for relevant troubleshooting steps.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "query": types.Schema(
                            type=types.Type.STRING,
                            description="Troubleshooting question or search query."
                        )
                    },
                    required=["query"]
                )
            )
        ]
    )
]

TOOL_FUNCTIONS = {
    "get_incident_details": get_incident_details,
    "find_incidents_by_priority": find_incidents_by_priority,
    "search_runbook_knowledge": search_runbook_knowledge,
}



def execute_agent_tool(tool_name: str, arguments: dict):
    tool_function = TOOL_FUNCTIONS.get(tool_name)

    if tool_function is None:
        raise ValueError(f"Unknown tool: {tool_name}")

    return tool_function(**arguments)

def run_agent_with_tools(user_request: str) -> str:
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_request)]
        )
    ]

    for _ in range(5):
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                tools=incident_tools
            )
        )

        candidate = response.candidates[0]
        function_calls = [
            part.function_call
            for part in candidate.content.parts
            if part.function_call is not None
        ]

        if not function_calls:
            return response.text or "No response generated."

        # Add Gemini's tool request to the conversation.
        contents.append(candidate.content)

        # Execute each requested Python tool.
        function_responses = []

        for function_call in function_calls:
            print("Gemini requested tool:", function_call.name)
            result = execute_agent_tool(
                function_call.name,
                dict(function_call.args)
            )

            print("Tool execution result:", result)

            function_responses.append(
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"result": result}
                )
            )

        # Send tool results back to Gemini.
        contents.append(
            types.Content(
                role="User",
                parts=function_responses
            )
        )

    return "Maximum tool execution steps reached."


def investigate_incident(incident_id: str) -> dict:
    # Step 1: Fetch the incident from PostgreSQL.
    incident = get_incident_by_id(incident_id)

    if incident is None:
        return {
            "incident_id": incident_id,
            "error": "Incident not found."
        }

    # Step 2: Classify the incident using its title.
    title = incident["title"].lower()

    if "database" in title or "connection" in title:
        incident_type = "database"
        focus = (
            "Focus on database service health, connection "
            "configuration, and network connectivity."
        )

    elif "login" in title or "authentication" in title:
        incident_type = "login"
        focus = (
            "Focus on login credentials, authentication, "
            "and account access troubleshooting."
        )

    elif "network" in title or "connectivity" in title:
        incident_type = "network"
        focus = (
            "Focus on network connectivity, outages, "
            "and communication between systems."
        )

    else:
        incident_type = "general"
        focus = (
            "Identify relevant troubleshooting steps from "
            "the runbook without assuming the root cause."
        )

    # Step 3: Build a focused RAG query.
    query = (
        f"Troubleshoot this IT incident: {incident['title']}. "
        f"Priority: {incident['priority']}. "
        f"Current status: {incident['status']}. "
        f"Incident category: {incident_type}. "
        f"{focus}"
    )

    # Step 4: Retrieve relevant knowledge and generate guidance.
    recommendation = generate_answer(query, top_k=2)

    # Step 5: Return the investigation result.
    return {
        "incident": incident,
        "incident_type": incident_type,
        "investigation": recommendation["answer"],
        "sources": recommendation["sources"]
    }
def decide_incident_tool(incident: dict) -> dict:
    title = incident["title"].lower()
    priority = incident["priority"].lower()

    if priority == "high":
        return {
            "tool": "find_incidents_by_priority",
            "priority": "High"
        }

    elif "database" in title or "connection" in title:
        return {
            "tool": "search_runbook_knowledge",
            "query": "Database connection troubleshooting steps"
        }

    elif "login" in title or "authentication" in title:
        return {
            "tool": "search_runbook_knowledge",
            "query": "Login and authentication troubleshooting steps"
        }

    elif "network" in title or "connectivity" in title:
        return {
            "tool": "search_runbook_knowledge",
            "query": "Network connectivity troubleshooting steps"
        }

    else:
        return {
            "tool": "get_incident_details",
            "incident_id": incident["incident_id"]
        }

def validate_agent_decision(decision: dict) -> bool:
    tool_name = decision.get("tool")

    required_arguments = {
        "get_incident_details": ["incident_id"],
        "find_incidents_by_priority": ["priority"],
        "search_runbook_knowledge": ["query"]
    }

    if tool_name not in required_arguments:
        return False

    for argument in required_arguments[tool_name]:
        if not decision.get(argument):
            return False

    return True
def execute_decision(incident: dict) -> dict:
    decision = decide_incident_tool(incident)

    tool_name = decision["tool"]

    arguments = {
        key: value
        for key, value in decision.items()
        if key != "tool"
    }

    if not validate_agent_decision(decision):
        return {
        "decision": decision,
        "tool_result": None,
        "success": False,
        "error": "Invalid agent decision or missing tool arguments."
    }

    try:
        result = execute_agent_tool(tool_name, arguments)

        print(
            f"Agent executed tool: {tool_name} | "
            f"Success: True"
        )

        return {
            "decision": decision,
            "tool_result": result,
            "success": True
        }

    except Exception as error:

        print(
            f"Agent tool failed: {tool_name} | "
            f"Error: {error}"
        )
        return {
            "decision": decision,
            "tool_result": None,
            "success": False,
            "error": str(error)
        }

def investigate_with_decision(incident_id: str) -> dict:
    incident = get_incident_details(incident_id)

    if "error" in incident:
        return incident

    # Existing agent decision
    result = execute_decision(incident)

    tool_name = result["decision"]["tool"]

    # ML priority prediction
    predicted_priority = predict_incident_priority(
        title=incident["title"],
        description=incident.get("description", "")
    )

    if tool_name == "find_incidents_by_priority":
        reason = (
            f"This incident has {incident['priority']} priority. "
            "The agent selected the priority-based incident search."
        )

    elif tool_name == "search_runbook_knowledge":
        reason = (
            "The agent identified the incident category "
            "and selected relevant runbook knowledge."
        )

    else:
        reason = (
            "No specific incident category or high priority "
            "was identified. The agent retrieved incident details."
        )

    if incident["priority"].lower() == "high":
        escalation = (
            "High-priority incident. Immediate investigation "
            "and support team escalation recommended."
        )
    elif incident["priority"].lower() == "medium":
        escalation = (
            "Medium-priority incident. Investigate and monitor progress."
        )
    else:
        escalation = (
            "Low-priority incident. Handle through standard support procedures."
        )

    return {
        "incident": incident,
        "agent_decision": result["decision"],
        "decision_reason": reason,
        "execution_success": result["success"],
        "execution_error": result.get("error"),
        "tool_result": result["tool_result"],
        "escalation_recommendation": escalation,
        "ml_predicted_priority": predicted_priority
    }
def generate_investigation_report(investigation_result: dict) -> dict:
    incident = investigation_result["incident"]
    tool_result = investigation_result["tool_result"]

    if not investigation_result["execution_success"]:
        return {
            "incident_id": incident["incident_id"],
            "report_status": "Failed",
            "summary": "Incident investigation could not be completed.",
            "error": investigation_result["execution_error"]
        }

    evidence = []

    if isinstance(tool_result, list):

        for item in tool_result:

            if not isinstance(item, dict):
                continue

            # Runbook evidence
            if "text" in item:
                evidence.append({
                    "evidence_type": "Runbook Knowledge",
                    "source": item.get("source", "Unknown"),
                    "chunk_id": item.get("chunk_id", "N/A"),
                    "similarity_score": item.get(
                        "similarity_score", "N/A"
                    ),
                    "content": item.get("text", "")
                })

            # Incident search evidence
            else:
                evidence.append({
                    "evidence_type": "Incident Record",
                    "incident_id": item.get(
                        "incidents_id",
                        item.get("incident_id", "N/A")
                    ),
                    "title": item.get("title", "N/A"),
                    "priority": item.get("priority", "N/A"),
                    "status": item.get("status", "N/A")
                })

    elif isinstance(tool_result, dict):
        evidence = tool_result

    else:
        evidence = {
            "message": "No structured evidence was returned.",
            "raw_result": str(tool_result)
        }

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
