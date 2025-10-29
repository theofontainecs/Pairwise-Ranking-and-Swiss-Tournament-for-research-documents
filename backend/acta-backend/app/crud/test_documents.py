from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from database.models import SelectedDocsTest, ScoreDocument, TestCriterion
from app.schemas.test_documents import TestDocumentWithDocument


async def get_test_documents(test_id: int, db: AsyncSession) -> list[TestDocumentWithDocument]:
    query = select(SelectedDocsTest, ScoreDocument).join(TestCriterion).join(
        ScoreDocument, and_(
            SelectedDocsTest.document_id == ScoreDocument.document_id,
            ScoreDocument.criterion_id == TestCriterion.criterion_id
        ),
        isouter=True
    ).where(SelectedDocsTest.test_id == test_id).options(
        selectinload(SelectedDocsTest.document),
        selectinload(ScoreDocument.criterion)
    )

    result = await db.execute(query)

    docs = result.all()

    return [
        TestDocumentWithDocument.model_validate(
            {
                **doc[0].__dict__,
                "score": doc[1].__dict__
            }
        )
        for doc in docs
    ]


async def add_test_document(test_id: int, document_id: int, db: AsyncSession) -> SelectedDocsTest:
    new_test_document = SelectedDocsTest(test_id=test_id, document_id=document_id)
    db.add(new_test_document)
    await db.commit()
    await db.refresh(new_test_document)
    return new_test_document


async def delete_test_document(test_id: int, document_id: int, db: AsyncSession) -> bool:
    query = select(SelectedDocsTest).where(
        SelectedDocsTest.test_id == test_id,
        SelectedDocsTest.document_id == document_id
    )
    result = await db.execute(query)
    test_document = result.scalars().first()

    if test_document:
        await db.delete(test_document)
        await db.commit()
        return True
    else:
        return False
