from database.models import Document, Publication
from app.schemas.documents import DocumentResponse, Document as DocumentSchema
from app.schemas.scores import Scores
from app.schemas.publications import Publication as PublicationSchema


def format_document(
        metadata: Document, publication: Publication, average: float
) -> DocumentResponse:
    return DocumentResponse(
        metadata=DocumentSchema.model_validate(metadata),
        scores=[Scores.model_validate(score) for score in metadata.scores],
        publication=PublicationSchema.model_validate(publication),
        average=average,
    )
