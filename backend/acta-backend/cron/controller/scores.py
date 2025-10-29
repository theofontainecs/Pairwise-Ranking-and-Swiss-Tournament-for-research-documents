from typing import Sequence

from sqlalchemy.sql.expression import asc, desc, select, update, and_
from sqlalchemy.sql.functions import func

from database import get_database_context
from database.models import ScoreDocument, Document


async def get_extremum_elos(criterion_id: int) -> tuple[int, int]:
    async with get_database_context() as session:
        min_elo = await session.execute(
            select(ScoreDocument.elo)
            .where(ScoreDocument.criterion_id == criterion_id)
            .order_by(asc(ScoreDocument.elo))
            .limit(1)
        )
        max_elo = await session.execute(
            select(ScoreDocument.elo)
            .where(ScoreDocument.criterion_id == criterion_id)
            .order_by(desc(ScoreDocument.elo))
            .limit(1)
        )
        return min_elo.scalar(), max_elo.scalar()


async def get_document_elo(
        document_id: int, criterion_id: int
) -> float | None:
    async with get_database_context() as session:
        score_entry = await session.execute(
            select(ScoreDocument.elo)
            .where(
                ScoreDocument.document_id == document_id,
                ScoreDocument.criterion_id == criterion_id
            )
        )
        return score_entry.scalar_one_or_none()


async def set_document_elo(
        document_id: int, criterion_id: int, elo: float
) -> None:
    async with get_database_context() as session:
        score = (await session.execute(
            select(ScoreDocument)
            .where(
                ScoreDocument.document_id == document_id,
                ScoreDocument.criterion_id == criterion_id
            )
        )).scalar_one_or_none()

        if score is None:
            score = ScoreDocument(
                document_id=document_id,
                criterion_id=criterion_id,
                elo=elo
            )
        else:
            score.elo = elo

        session.add(score)
        await session.commit()


async def get_documents_closest_to_elo(
        criterion_id: int, elo: float, number: int = 10
) -> list[int] | None:
    async with get_database_context() as session:
        document = await session.execute(
            select(ScoreDocument.document_id)
            .where(ScoreDocument.criterion_id == criterion_id)
            .order_by(func.abs(ScoreDocument.elo - elo))
            .limit(number)
        )
        return document.scalars().all()


async def update_scores(criterion_id: int) -> None:
    async with get_database_context() as session:
        min_elo, max_elo = await get_extremum_elos(criterion_id)

        value = (ScoreDocument.elo - min_elo) / (max_elo - min_elo) * 20 if max_elo != min_elo else 10
        await session.execute(
            update(ScoreDocument).where(ScoreDocument.criterion_id == criterion_id).values(
                score=value
            )
        )


async def get_documents_with_no_elo(
        criterion_id: int, number: int = 1, tournament_document: bool = False
) -> list[int]:
    async with get_database_context() as session:
        document = await session.execute(
            select(Document.id)
            .join(
                ScoreDocument,
                and_(Document.id == ScoreDocument.document_id, ScoreDocument.criterion_id == criterion_id), isouter=True
            )
            .where(
                and_(
                    Document.file_type == 'pdf',
                    Document.content.isnot(None),
                    ScoreDocument.document_id.is_(None),
                    Document.tournament_document.is_(True) if tournament_document else True
                )
            )
            .group_by(Document.id).order_by(func.random()).limit(number)
        )
        return document.scalars().all()


async def get_documents_id_ordered_by_elo_desc(criterion_id: int, number: int, tournament_documents: bool = True) -> \
        Sequence[
            int]:
    async with get_database_context() as session:
        documents = await session.execute(
            select(Document.id).join(
                ScoreDocument, and_(
                    ScoreDocument.document_id == Document.id, ScoreDocument.criterion_id == criterion_id
                )
            ).where(
                Document.tournament_document.is_(tournament_documents) if tournament_documents else True
            ).order_by(desc(ScoreDocument.elo)).limit(number)
        )

        return documents.scalars().all()


async def initialize_elo(document_id: int, criterion_id: int, default_elo: float = 1500):
    async with get_database_context() as session:
        score_entry = (await session.execute(
            select(ScoreDocument).where(
                and_(ScoreDocument.document_id == document_id, ScoreDocument.criterion_id == criterion_id)
            ).limit(1)
        )).scalar_one_or_none()

        if score_entry is not None:
            return

        new_score = ScoreDocument(
            document_id=document_id,
            criterion_id=criterion_id,
            elo=default_elo
        )

        session.add(new_score)
        await session.commit()
