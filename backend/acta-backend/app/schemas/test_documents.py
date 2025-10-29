from pydantic import BaseModel, ConfigDict

from app.schemas.documents import Document
from app.schemas.scores import Scores


class TestDocument(BaseModel):
    document_id: int
    test_id: int


class TestDocumentWithDocument(BaseModel):
    document_id: int
    test_id: int
    document: Document
    score: Scores

    model_config = ConfigDict(from_attributes=True)
