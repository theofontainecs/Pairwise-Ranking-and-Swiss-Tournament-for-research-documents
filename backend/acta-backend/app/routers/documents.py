from typing import Annotated

from fastapi import HTTPException, Query

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.crud.documents import (
    get_documents_with_ponderation,
    get_document_with_ponderation, get_documents_short,
)
from database import get_database
from app.schemas.documents import DocumentSearchParams, ShortDocument

router = APIRouter(prefix="/api", tags=["documents"])


@router.get("/documents")
async def get_documents(
        params: Annotated[DocumentSearchParams, Query()],
        session: AsyncSession = Depends(get_database),
):
    """
    Get documents based on the provided search parameters and ponderation.
    """
    return await get_documents_with_ponderation(params, session)


@router.get("/document/{document_id}")
async def get_document(
        document_id: int,
        weighting_id: int = None,
        session: AsyncSession = Depends(get_database),
):
    """
    Get a specific document by its ID.
    """
    # Implement the logic to retrieve a document by its ID
    document = await get_document_with_ponderation(document_id, weighting_id, session)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.get("/documents/search", response_model=list[ShortDocument])
async def search_documents(
        query: str = Query(default=""),
        limit: int = Query(default=10, ge=1, le=100),
        session: AsyncSession = Depends(get_database),
):
    return await get_documents_short(query, limit, session)
