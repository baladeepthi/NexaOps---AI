from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.deep_learning_model import predict_deep_learning_priority
from app.response_utils import success_response

router = APIRouter(
    prefix="/torch",
    tags=["Deep Learning"],
)


class TorchPredictionRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=1000)


@router.post("/predict-priority")
def predict_torch_priority(request: TorchPredictionRequest):
    try:
        result = predict_deep_learning_priority(
            request.title,
            request.description,
        )

        return success_response(
            message="Incident priority predicted successfully",
            data=result,
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail="PyTorch model files not found. Please train the model first.",
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="PyTorch prediction failed.",
        ) from error