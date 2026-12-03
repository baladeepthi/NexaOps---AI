import json
import urllib.error
import urllib.request

import pandas as pd
import streamlit as st


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="NexaOps AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = "http://127.0.0.1:8000"


# ==================================================
# API FUNCTIONS
# ==================================================

def send_api_request(endpoint, method="GET", payload=None):
    url = f"{API_BASE_URL}{endpoint}"

    try:
        body = None

        if payload is not None:
            body = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method=method,
        )

        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not result.get("success"):
            return None, result.get("message", "API request failed")

        return result.get("data"), None

    except urllib.error.HTTPError as error:
        try:
            error_data = json.loads(error.read().decode("utf-8"))
            return None, error_data.get(
                "message",
                error_data.get("detail", f"HTTP {error.code}"),
            )
        except (json.JSONDecodeError, ValueError):
            return None, f"HTTP error: {error.code}"

    except urllib.error.URLError:
        return None, "Unable to connect to FastAPI."

    except Exception as error:
        return None, str(error)


def get_api_data(endpoint):
    return send_api_request(endpoint, method="GET")


def post_api_data(endpoint, payload):
    return send_api_request(endpoint, method="POST", payload=payload)


def put_api_data(endpoint, payload):
    return send_api_request(endpoint, method="PUT", payload=payload)


def delete_api_data(endpoint):
    return send_api_request(endpoint, method="DELETE")


# ==================================================
# INCIDENT DATA
# ==================================================

def load_incidents():
    data, error = get_api_data("/incidents")

    if error:
        return None, error

    if not isinstance(data, dict):
        return None, "Unexpected response format."

    incidents = data.get("incidents", [])

    if not isinstance(incidents, list):
        return None, "Invalid incident data received."

    return incidents, None


# ==================================================
# CUSTOM STYLING
# ==================================================

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
    }

    .dashboard-title {
        font-size: 34px;
        font-weight: 700;
        color: #4A90E2;
    }

    .dashboard-subtitle {
        color: #9CA3AF;
        font-size: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("🤖 NexaOps AI")
st.sidebar.caption("Enterprise Operations Copilot")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Incident Management",
        "AI Priority Prediction",
        "RAG Knowledge Assistant",
        "Deep Learning",
        "Agentic AI Investigation",
        "Model Comparison",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Powered by Deepthi")


# ==================================================
# HEADER
# ==================================================

st.markdown(
    '<div class="dashboard-title">NexaOps AI</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'AI-Powered Enterprise Incident Management and Operations Copilot'
    '</div>',
    unsafe_allow_html=True,
)

st.write("")


# Load incidents for pages that need them
incidents, api_error = load_incidents()


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.subheader("Operations Overview")

    if api_error:
        st.warning(api_error)

    else:
        total_incidents = len(incidents)

        high_priority = sum(
            1
            for incident in incidents
            if str(incident.get("priority", "")).lower() == "high"
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Incidents", total_incidents)

        with col2:
            st.metric("High Priority", high_priority)

        with col3:
            st.metric("AI Models", "2")

        with col4:
            st.metric("AI Capabilities", "5")

    st.write("")
    st.subheader("Platform Capabilities")

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            "**Incident Management**\n\n"
            "Create, view, update and delete enterprise incidents."
        )

        st.info(
            "**RAG Knowledge Assistant**\n\n"
            "Retrieve relevant runbook information and generate answers."
        )

        st.info(
            "**Agentic AI Investigation**\n\n"
            "Investigate incidents using an AI-assisted tool workflow."
        )

    with col2:
        st.info(
            "**Machine Learning**\n\n"
            "Predict incident priority using a trained ML model."
        )

        st.info(
            "**Deep Learning**\n\n"
            "Predict incident priority using a PyTorch neural network."
        )

        st.info(
            "**Model Comparison**\n\n"
            "Compare traditional ML and deep learning performance."
        )


# ==================================================
# INCIDENT MANAGEMENT
# ==================================================

elif page == "Incident Management":

    st.subheader("Incident Management")

    if st.session_state.get("update_success"):
        st.success(st.session_state.pop("update_success"))

    if st.session_state.get("delete_success"):
        st.success(st.session_state.pop("delete_success"))

    if st.button("🔄 Refresh Incidents"):
        st.rerun()

    incidents, api_error = load_incidents()

    if api_error:
        st.error(api_error)

    elif incidents:
        st.success(f"{len(incidents)} incidents fetched successfully.")

        st.dataframe(
            incidents,
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No incidents found in the database.")

    st.divider()

    # CREATE INCIDENT

    st.subheader("Create New Incident")

    with st.form("create_incident_form", clear_on_submit=True):

        new_incident_id = st.text_input(
            "Incident ID",
            placeholder="Example: INC011",
        )

        new_title = st.text_input(
            "Incident Title",
            placeholder="Example: Application Login Failure",
        )

        new_priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High", "Critical"],
            key="create_priority",
        )

        new_status = st.selectbox(
            "Status",
            ["Open", "In Progress", "Resolved", "Closed"],
            key="create_status",
        )

        create_submitted = st.form_submit_button(
            "Create Incident",
            use_container_width=True,
        )

    if create_submitted:

        if not new_incident_id.strip() or not new_title.strip():
            st.error("Please enter Incident ID and Incident Title.")

        else:
            payload = {
                "incident_id": new_incident_id.strip(),
                "title": new_title.strip(),
                "priority": new_priority,
                "status": new_status,
            }

            result, error = post_api_data("/incidents", payload)

            if error:
                st.error(f"Incident creation failed: {error}")
            else:
                st.success("Incident created successfully!")
                st.rerun()

    st.divider()

    # UPDATE INCIDENT

    st.subheader("Update Existing Incident")

    if incidents:

        incident_ids = [
            incident.get("incidents_id")
            for incident in incidents
            if incident.get("incidents_id")
        ]

        if incident_ids:

            selected_incident_id = st.selectbox(
                "Select Incident ID",
                incident_ids,
                key="update_incident_selection",
            )

            selected_incident = next(
                (
                    incident
                    for incident in incidents
                    if incident.get("incidents_id") == selected_incident_id
                ),
                None,
            )

            if selected_incident:

                st.write("Current Incident Details")
                st.json(selected_incident)

                current_title = selected_incident.get("title", "")
                current_priority = selected_incident.get("priority", "Medium")
                current_status = selected_incident.get("status", "Open")

                priority_options = ["Low", "Medium", "High", "Critical"]
                status_options = [
                    "Open",
                    "In Progress",
                    "Resolved",
                    "Closed",
                ]

                if current_priority not in priority_options:
                    priority_options.append(current_priority)

                if current_status not in status_options:
                    status_options.append(current_status)

                with st.form("update_incident_form"):

                    updated_title = st.text_input(
                        "Update Title",
                        value=current_title,
                    )

                    updated_priority = st.selectbox(
                        "Update Priority",
                        priority_options,
                        index=priority_options.index(current_priority),
                    )

                    updated_status = st.selectbox(
                        "Update Status",
                        status_options,
                        index=status_options.index(current_status),
                    )

                    update_submitted = st.form_submit_button(
                        "Save Changes",
                        use_container_width=True,
                    )

                if update_submitted:

                    if not updated_title.strip():
                        st.error("Incident title cannot be empty.")

                    else:
                        update_payload = {
                            "incident_id": selected_incident_id,
                            "title": updated_title.strip(),
                            "priority": updated_priority,
                            "status": updated_status,
                        }

                        result, error = put_api_data(
                            f"/incidents/{selected_incident_id}",
                            update_payload,
                        )

                        if error:
                            st.error(f"Incident update failed: {error}")
                        else:
                            st.session_state["update_success"] = (
                                "Incident updated successfully!"
                            )
                            st.rerun()

        else:
            st.info("No valid Incident IDs available.")

    else:
        st.info("Create an incident before trying to update it.")

    st.divider()

    # DELETE INCIDENT

    st.subheader("Delete Incident")

    if incidents:

        delete_incident_ids = [
            incident.get("incidents_id")
            for incident in incidents
            if incident.get("incidents_id")
        ]

        if delete_incident_ids:

            selected_delete_id = st.selectbox(
                "Select Incident to Delete",
                delete_incident_ids,
                key="delete_incident_selection",
            )

            confirm_delete = st.checkbox(
                f"I confirm that I want to delete {selected_delete_id}",
                key="confirm_delete_incident",
            )

            if st.button(
                "🗑️ Delete Incident",
                use_container_width=True,
            ):

                if not confirm_delete:
                    st.warning(
                        "Please confirm before deleting the incident."
                    )

                else:
                    result, error = delete_api_data(
                        f"/incidents/{selected_delete_id}"
                    )

                    if error:
                        st.error(f"Incident deletion failed: {error}")
                    else:
                        st.session_state["delete_success"] = (
                            f"Incident {selected_delete_id} deleted successfully!"
                        )
                        st.rerun()

        else:
            st.info("No valid Incident IDs available.")

    else:
        st.info("No incidents available to delete.")


# ==================================================
# AI PRIORITY PREDICTION - TRADITIONAL ML
# ==================================================

elif page == "AI Priority Prediction":

    st.subheader("Machine Learning Priority Prediction")

    st.write(
        "Predict incident priority using the trained "
        "traditional Machine Learning model."
    )

    with st.form("ml_prediction_form"):

        ml_title = st.text_input(
            "Incident Title",
            placeholder="Example: Application login failure",
            key="ml_title",
        )

        ml_description = st.text_area(
            "Incident Description",
            placeholder="Describe the incident in detail...",
            height=150,
            key="ml_description",
        )

        ml_submitted = st.form_submit_button(
            "Predict Priority",
            use_container_width=True,
        )

    if ml_submitted:

        if len(ml_title.strip()) < 3:
            st.error("Title must contain at least 3 characters.")

        elif len(ml_description.strip()) < 5:
            st.error("Description must contain at least 5 characters.")

        else:
            payload = {
                "title": ml_title.strip(),
                "description": ml_description.strip(),
            }

            with st.spinner("Machine Learning model is predicting..."):
                result, error = post_api_data(
                    "/ml/predict-priority",
                    payload,
                )

            if error:
                st.error(f"Prediction failed: {error}")

            elif isinstance(result, dict):
                predicted_priority = result.get("predicted_priority")

                if predicted_priority is not None:
                    st.success("Priority prediction completed!")
                    st.metric(
                        "Predicted Incident Priority",
                        str(predicted_priority),
                    )
                else:
                    st.warning("Unexpected prediction response.")
                    st.json(result)

            else:
                st.warning("Unexpected prediction response.")
                st.write(result)


# ==================================================
# RAG KNOWLEDGE ASSISTANT
# ==================================================

elif page == "RAG Knowledge Assistant":

    st.subheader("RAG Knowledge Assistant")

    st.write(
        "Search enterprise runbooks and get AI-generated answers "
        "grounded in retrieved knowledge."
    )

    rag_tab1, rag_tab2 = st.tabs(
        ["📚 Runbook Search", "🤖 Ask NexaOps AI"]
    )

    # RUNBOOK SEARCH

    with rag_tab1:

        st.subheader("Search Runbook Knowledge")

        with st.form("rag_search_form"):

            search_query = st.text_area(
                "Enter your search query",
                placeholder="Example: How do I troubleshoot application login issues?",
                height=120,
            )

            search_top_k = st.slider(
                "Number of relevant results",
                min_value=1,
                max_value=4,
                value=2,
                key="rag_search_top_k",
            )

            search_submitted = st.form_submit_button(
                "🔍 Search Runbook",
                use_container_width=True,
            )

        if search_submitted:

            if len(search_query.strip()) < 3:
                st.error("Please enter at least 3 characters.")

            else:
                payload = {
                    "query": search_query.strip(),
                    "top_k": search_top_k,
                }

                with st.spinner("Searching runbook knowledge..."):
                    result, error = post_api_data(
                        "/rag/search",
                        payload,
                    )

                if error:
                    st.error(f"Runbook search failed: {error}")

                elif isinstance(result, dict):

                    results = result.get("results", [])

                    st.success(
                        f"Retrieved {len(results)} relevant runbook results."
                    )

                    if results:

                        for index, item in enumerate(results, start=1):

                            with st.expander(
                                f"Result {index} — "
                                f"{item.get('source', 'Unknown source')}",
                                expanded=True,
                            ):

                                col1, col2 = st.columns(2)

                                with col1:
                                    st.caption("Chunk ID")
                                    st.write(item.get("chunk_id", "N/A"))

                                with col2:
                                    st.caption("Similarity Score")
                                    st.metric(
                                        "Similarity",
                                        item.get("similarity_score", "N/A"),
                                    )

                                st.markdown("**Retrieved Content**")
                                st.write(
                                    item.get("text", "No content available.")
                                )

                    else:
                        st.info("No relevant runbook results found.")

                else:
                    st.warning("Unexpected runbook search response.")
                    st.write(result)

    # ASK NEXAOPS AI

    with rag_tab2:

        st.subheader("Ask NexaOps AI")

        st.info(
            "Ask a question about enterprise IT incidents. "
            "The assistant retrieves relevant runbook content "
            "before generating an answer."
        )

        with st.form("rag_ask_form"):

            user_question = st.text_area(
                "Your Question",
                placeholder=(
                    "Example: What should I do when the database "
                    "connection fails?"
                ),
                height=120,
            )

            answer_top_k = st.slider(
                "Number of context chunks",
                min_value=1,
                max_value=4,
                value=2,
                key="rag_answer_top_k",
            )

            ask_submitted = st.form_submit_button(
                "🤖 Generate Answer",
                use_container_width=True,
            )

        if ask_submitted:

            if not user_question.strip():
                st.warning("Please enter a question.")

            else:
                with st.spinner(
                    "NexaOps AI is generating your answer..."
                ):
                    result, error = post_api_data(
                        "/rag/ask",
                        {
                            "query": user_question.strip(),
                            "top_k": answer_top_k,
                        },
                    )

                if error:
                    st.error(f"AI answer generation failed: {error}")

                elif isinstance(result, dict):

                    st.success("Answer generated successfully!")

                    st.subheader("🤖 NexaOps AI Answer")
                    st.markdown(
                        result.get("answer", "No answer generated.")
                    )

                    st.subheader("📚 Sources")

                    sources = result.get("sources", [])

                    if sources:
                        for source in sources:
                            st.write(
                                f"Source: {source.get('source', 'Unknown')} | "
                                f"Chunk ID: {source.get('chunk_id', 'N/A')} | "
                                f"Similarity: "
                                f"{source.get('similarity_score', 'N/A')}"
                            )
                    else:
                        st.info("No source information returned.")

                else:
                    st.error("Unable to generate an answer.")


# ==================================================
# DEEP LEARNING - PYTORCH
# ==================================================

elif page == "Deep Learning":

    st.subheader("Deep Learning Priority Prediction")

    st.write(
        "Predict incident priority using a trained "
        "PyTorch neural network."
    )

    with st.form("torch_prediction_form"):

        torch_title = st.text_input(
            "Incident Title",
            placeholder="Example: Database server is unavailable",
            key="torch_title",
        )

        torch_description = st.text_area(
            "Incident Description",
            placeholder="Describe the incident in detail...",
            height=150,
            key="torch_description",
        )

        torch_submitted = st.form_submit_button(
            "🧠 Predict Using Deep Learning",
            use_container_width=True,
        )

    if torch_submitted:

        if len(torch_title.strip()) < 3:
            st.error("Title must contain at least 3 characters.")

        elif len(torch_description.strip()) < 5:
            st.error("Description must contain at least 5 characters.")

        else:
            payload = {
                "title": torch_title.strip(),
                "description": torch_description.strip(),
            }

            with st.spinner("PyTorch model is predicting..."):
                result, error = post_api_data(
                    "/torch/predict-priority",
                    payload,
                )

            if error:
                st.error(f"Deep Learning prediction failed: {error}")

            elif isinstance(result, dict):

                st.success("Deep Learning prediction completed!")

                predicted_priority = result.get("predicted_priority")

                if predicted_priority is not None:
                    st.metric(
                        "Predicted Incident Priority",
                        str(predicted_priority),
                    )

                st.subheader("Prediction Details")
                st.json(result)

            else:
                st.warning("Unexpected prediction response.")
                st.write(result)


# ==================================================
# AGENTIC AI INVESTIGATION
# ==================================================

elif page == "Agentic AI Investigation":

    st.subheader("Agentic AI Incident Investigation")

    st.write(
        "Investigate an incident using the existing agent-assisted "
        "workflow, runbook evidence and priority prediction."
    )

    st.info(
        "Enter an existing Incident ID to generate an investigation report."
    )

    with st.form("agent_investigation_form"):

        agent_incident_id = st.text_input(
            "Incident ID",
            placeholder="Example: INC001",
        )

        agent_submitted = st.form_submit_button(
            "🤖 Start Agent Investigation",
            use_container_width=True,
        )

    if agent_submitted:

        if not agent_incident_id.strip():
            st.warning("Please enter an Incident ID.")

        else:
            endpoint = (
                f"/incidents/{agent_incident_id.strip()}/investigate-agent"
            )

            with st.spinner(
                "Agent workflow is investigating the incident..."
            ):
                result, error = get_api_data(endpoint)

            if error:
                st.error(f"Investigation failed: {error}")

            elif isinstance(result, dict):

                st.success("Agent investigation completed!")

                st.subheader("📋 Investigation Status")
                st.write(result.get("report_status", "Unknown"))

                st.subheader("🚨 Incident Details")
                st.json(result.get("incident_details", {}))

                st.subheader("🧠 Agent Decision")
                st.json(result.get("agent_decision", {}))

                st.subheader("💡 Decision Reason")
                st.write(
                    result.get(
                        "decision_reason",
                        "No decision reason available.",
                    )
                )

                st.subheader("📚 Investigation Evidence")
                st.json(result.get("evidence", {}))

                st.subheader("⚠️ Escalation Recommendation")
                st.info(
                    result.get(
                        "escalation_recommendation",
                        "No recommendation available.",
                    )
                )

                if result.get("ml_predicted_priority"):
                    st.subheader("ML Priority Prediction")
                    st.metric(
                        "Predicted Priority",
                        str(result["ml_predicted_priority"]),
                    )

            else:
                st.error("No investigation result received.")


# ==================================================
# MODEL COMPARISON
# ==================================================

elif page == "Model Comparison":

    st.subheader("Machine Learning vs Deep Learning")

    st.write(
        "Compare Logistic Regression and the PyTorch Neural Network "
        "using the same training and testing split."
    )

    st.warning(
        "This comparison trains both models when the endpoint is called. "
        "Results are preliminary and depend on the available dataset."
    )

    if st.button(
        "📊 Run Model Comparison",
        use_container_width=True,
    ):

        with st.spinner(
            "Training and evaluating both models. Please wait..."
        ):
            result, error = get_api_data("/model-comparison")

        if error:
            st.error(f"Model comparison failed: {error}")
            st.caption(
                "The FastAPI /model-comparison endpoint must be available "
                "for this page to return results."
            )

        elif isinstance(result, dict):

            st.success("Model comparison completed!")

            dataset_info = result.get("dataset", {})

            if dataset_info:
                st.subheader("Dataset Information")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Total Samples",
                        dataset_info.get("total_samples", "N/A"),
                    )

                with col2:
                    st.metric(
                        "Training Samples",
                        dataset_info.get("training_samples", "N/A"),
                    )

                with col3:
                    st.metric(
                        "Testing Samples",
                        dataset_info.get("testing_samples", "N/A"),
                    )

                st.write(
                    "Priority Classes:",
                    ", ".join(
                        dataset_info.get("priority_classes", [])
                    ),
                )

            comparison = result.get("comparison", [])

            if comparison:

                comparison_df = pd.DataFrame(comparison)

                st.subheader("Model Performance")

                st.dataframe(
                    comparison_df,
                    use_container_width=True,
                    hide_index=True,
                )

                metric_columns = [
                    "Accuracy",
                    "Precision",
                    "Recall",
                    "F1 Score",
                ]

                available_metrics = [
                    column
                    for column in metric_columns
                    if column in comparison_df.columns
                ]

                if available_metrics:
                    st.subheader("Performance Metrics")

                    chart_df = comparison_df.set_index("Model")[
                        available_metrics
                    ]

                    st.bar_chart(chart_df)

                if "Training Time (seconds)" in comparison_df.columns:
                    st.subheader("Training Time")

                    time_df = comparison_df[
                        ["Model", "Training Time (seconds)"]
                    ].set_index("Model")

                    st.bar_chart(time_df)

            else:
                st.warning("No model comparison results were returned.")

            if result.get("note"):
                st.info(result["note"])

        else:
            st.warning("Unexpected model comparison response.")
            st.write(result)