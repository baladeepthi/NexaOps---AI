from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.priority_prediction import predict_incident_priority
from app.response_utils import success_response

router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"],
)


class PriorityPredictionRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=1000)


@router.post("/predict-priority")
def predict_priority(request: PriorityPredictionRequest):
    try:
        prediction = predict_incident_priority(
            title=request.title,
            description=request.description,
        )

        return success_response(
            message="Incident priority predicted successfully",
            data={
                "predicted_priority": prediction,
            },
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to predict incident priority.",
        ) from error