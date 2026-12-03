from app.services.incident_agent import run_agent_with_tools


def main():
    request = """
    Investigate incident INC001.

    Analyze the incident and decide which available tools
    are necessary to investigate it.

    Use the retrieved information to provide a clear
    incident summary and recommended next steps.
    """

    result = run_agent_with_tools(request)

    print("\nNEXAOPS AI AGENT RESPONSE\n")
    print(result)


if __name__ == "__main__":
    main()