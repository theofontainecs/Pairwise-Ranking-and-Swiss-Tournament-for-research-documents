from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio.session import AsyncSession

from database import get_database
from app.schemas.test_documents import TestDocument, TestDocumentWithDocument
import app.crud.test_documents as crud

router = APIRouter(prefix="/api/test/documents", tags=["test_documents"])


@router.get("", response_model=list[TestDocumentWithDocument])
async def get_test_documents(test_id: int, db: AsyncSession = Depends(get_database)):
    return await crud.get_test_documents(test_id=test_id, db=db)


@router.post("", response_model=TestDocument)
async def add_test_document(
        test_document: TestDocument, db: AsyncSession = Depends(get_database)
):
    return await crud.add_test_document(test_id=test_document.test_id, document_id=test_document.document_id, db=db)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def delete_test_document(
        test_id: int, document_id: int, db: AsyncSession = Depends(get_database)
):
    success = await crud.delete_test_document(test_id=test_id, document_id=document_id, db=db)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Test document with test_id {test_id} and document_id {document_id} not found",
        )
