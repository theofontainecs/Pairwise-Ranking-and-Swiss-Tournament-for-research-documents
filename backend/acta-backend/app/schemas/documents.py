from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from app.schemas.publications import Publication
from app.schemas.scores import Scores
from datetime import datetime


class DocumentSearchParams(BaseModel):
    """
    Request model for searching documents.
    """

    query: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    weighting_id: int
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    disabled_criteria: Optional[list[int]] = []
    organisms : Optional[list[str]] = []
    tags : Optional[list[int]] = []


class Document(BaseModel):
    """
    Model for storing document metadata.
    """
    id: int
    title: str | None
    url: str
    created_at: datetime | None
    file_type: str | None

    model_config = ConfigDict(from_attributes=True)


class DocumentResponse(BaseModel):
    metadata: Document
    scores: list[Scores]
    average: float
    publication: Publication


class ShortDocument(BaseModel):
    id: int
    title: str | None
    url: str

    model_config = ConfigDict(from_attributes=True)
