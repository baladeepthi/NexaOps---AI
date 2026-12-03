from typing import Any
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.services.model_comparison import compare_models
from pydantic import BaseModel

from app.ml_router import router as ml_router
from app.torch_router import router as torch_router
from app.rag_router import router as rag_router

from app.response_utils import success_response, error_response

from app.services.incident_service import (
    get_all_incidents,
    get_incident_by_id as fetch_incident_by_id,
    get_incidents_by_priority as fetch_incidents_by_priority,
    create_incident,
    update_incident,
    delete_incident,
)

from app.services.incident_agent import investigate_incident


app = FastAPI(title="NexaOps AI", version="1.0.0")

app.include_router(rag_router)
app.include_router(ml_router)
app.include_router(torch_router)


# Request model
class IncidentCreate(BaseModel):
    incident_id: str
    title: str
    priority: str
    status: str


# Standard HTTP error response
@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    message = (
        exc.detail
        if isinstance(exc.detail, str)
        else "The request could not be completed."
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(message),
        headers=exc.headers,
    )


# Standard validation error response
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    return JSONResponse(
        status_code=422,
        content=error_response("Please check the request details and try again."),
    )


# Home
@app.get("/")
def home():
    return success_response(
        message="NexaOps AI API is running successfully",
        data={
            "application": "NexaOps AI",
            "version": "1.0.0",
        },
    )


# Get all incidents
@app.get("/incidents")
def get_incidents():
    try:
        incidents = get_all_incidents()

        return success_response(
            message="Incidents fetched successfully",
            data={
                "incidents": incidents,
            },
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch incidents.",
        ) from error


# Get incident by ID
@app.get("/incidents/{incident_id}")
def get_incident_by_id(incident_id: str):
    try:
        incident = fetch_incident_by_id(incident_id)

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found.",
            )

        return success_response(
            message="Incident details fetched successfully",
            data={
                "incident": incident,
            },
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch incident details.",
        ) from error


# Get incidents by priority
@app.get("/incidents/priority/{priority}")
def get_incidents_by_priority(priority: str):
    allowed_priorities = {"High", "Medium", "Low"}

    normalized_priority = priority.strip().capitalize()

    if normalized_priority not in allowed_priorities:
        raise HTTPException(
            status_code=400,
            detail="Invalid priority. Allowed values: High, Medium, Low."
        )

    try:
        incidents = fetch_incidents_by_priority(normalized_priority)

        return success_response(
            message="Incidents filtered successfully",
            data={
                "incidents": incidents,
            },
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to filter incidents.",
        ) from error


# Create incident
@app.post("/incidents")
def create_new_incident(incident: IncidentCreate):
    try:
        created_incident = create_incident(
            incident.model_dump()
        )

        return success_response(
            message="Incident created successfully",
            data={
                "incident": created_incident,
            },
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Failed to create incident.",
        ) from error


# Update incident
@app.put("/incidents/{incident_id}")
def update_existing_incident(
    incident_id: str,
    incident: IncidentCreate,
):
    try:
        updated_incident = update_incident(
            incident_id,
            incident.model_dump(),
        )

        if updated_incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found.",
            )

        return success_response(
            message="Incident updated successfully",
            data={
                "incident": updated_incident,
            },
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to update incident.",
        ) from error


# Delete incident
@app.delete("/incidents/{incident_id}")
def delete_existing_incident(incident_id: str):
    try:
        deleted = delete_incident(incident_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Incident not found.",
            )

        return success_response(
            message="Incident deleted successfully",
            data={
                "incident_id": incident_id,
            },
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete incident.",
        ) from error


# Basic incident investigation
@app.get("/incidents/{incident_id}/investigate")
def investigate_existing_incident(incident_id: str):
    try:
        result = investigate_incident(incident_id)

        if "error" in result:
            raise HTTPException(
                status_code=404,
                detail=result["error"],
            )

        return success_response(
            message="Incident investigation completed successfully",
            data=result,
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Failed to investigate incident.",
        ) from error


# Agent investigation
@app.get("/incidents/{incident_id}/investigate-agent")
def investigate_incident_with_agent(incident_id: str):
    try:
        from app.services.incident_agent import run_incident_investigation

        result = run_incident_investigation(incident_id)

        if "error" in result:
            raise HTTPException(
                status_code=404,
                detail=result["error"],
            )

        return success_response(
            message="Agent investigation completed successfully",
            data=result,
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Agent investigation failed.",
        ) from error


# Investigation report
@app.get("/incidents/{incident_id}/investigation-report")
def get_incident_investigation_report(incident_id: str):
    try:
        from app.services.incident_agent import run_incident_investigation

        result = run_incident_investigation(incident_id)

        if "error" in result:
            raise HTTPException(
                status_code=404,
                detail=result["error"],
            )

        return success_response(
            message="Investigation report generated successfully",
            data=result,
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate investigation report.",
        ) from error
@app.get("/model-comparison")
def get_model_comparison():
    try:
        result = compare_models()

        return success_response(
            message="Model comparison completed successfully",
            data=result,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to complete model comparison: {str(error)}",
        ) from error