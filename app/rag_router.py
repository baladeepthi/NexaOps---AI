from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.rag_service import search_runbook, generate_answer
from app.response_utils import success_response

router = APIRouter(prefix="/rag", tags=["RAG"])


class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)
    top_k: int = Field(default=2, ge=1, le=4)


@router.post("/search")
def search_knowledge(request: SearchRequest):
    try:
        results = search_runbook(
            query=request.query,
            top_k=request.top_k,
        )

        return success_response(
            message="Runbook search completed successfully",
            data={
                "query": request.query,
                "results": results,
            },
        )

    except Exception as exc:
        print("RAG SEARCH ERROR:", repr(exc))

        raise HTTPException(
            status_code=500,
            detail=f"Unable to search the runbook: {str(exc)}",
        ) from exc


@router.post("/ask")
def ask_knowledge(request: SearchRequest):
    print("RAG ASK REQUEST RECEIVED:", request.query)

    try:
        result = generate_answer(
            query=request.query,
            top_k=request.top_k,
        )

        print("RAG ANSWER GENERATED SUCCESSFULLY")

        return success_response(
            message="Answer generated successfully",
            data=result,
        )

    except Exception as exc:
        import traceback

        print("RAG ANSWER ERROR:", repr(exc))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate an answer: {str(exc)}",
        ) from exc