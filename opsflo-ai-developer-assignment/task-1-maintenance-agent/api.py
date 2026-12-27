"""HTTP interface for the maintenance agent: POST /complaints."""

import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from classifier import ClassificationError, classify_complaint
from database import save_complaint

logger = logging.getLogger(__name__)

app = FastAPI(title="Intelligent Maintenance Agent")


class ComplaintRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    complaint: str = Field(min_length=1, max_length=2000)


class ComplaintResponse(BaseModel):
    id: int
    complaint: str
    category: str
    priority: str
    reason: str


@app.post("/complaints", response_model=ComplaintResponse, status_code=201)
def create_complaint(request: ComplaintRequest):
    try:
        result = classify_complaint(request.complaint)
    except ClassificationError as exc:
        # Keep provider details in the server log, not in the reply.
        logger.error("%s", exc)
        raise HTTPException(
            status_code=502, detail="Could not classify the complaint."
        ) from exc

    record_id = save_complaint(request.complaint, result)
    return ComplaintResponse(
        id=record_id, complaint=request.complaint, **result.model_dump()
    )
