from datetime import datetime
from typing import Optional

from sqlalchemy.orm import selectinload
from sqlalchemy.sql.expression import select, and_, desc, delete, asc, update
from sqlalchemy.sql.functions import func

from database import get_database_context
from database.models import ScoreDocumentTest, HistoriqueDuelTest


async def get_test_documents_id_ordered_by_elo_desc(test_id: int):
    async with get_database_context() as session:
        documents = (await session.execute(
            select(ScoreDocumentTest.document_id).where(
                ScoreDocumentTest.test_id == test_id
            ).order_by(desc(ScoreDocumentTest.elo))
        )).scalars().all()

        return documents


# Scores functions

async def initialize_test_elo(document_id: int, test_id: int, default_elo: float = 1500):
    async with get_database_context() as session:
        score_entry = (await session.execute(
            select(ScoreDocumentTest).where(
                and_(ScoreDocumentTest.document_id == document_id, ScoreDocumentTest.test_id == test_id)
            ).limit(1)
        )).scalar_one_or_none()

        if score_entry is not None:
            return

        new_score = ScoreDocumentTest(
            document_id=document_id,
            test_id=test_id,
            elo=default_elo
        )

        session.add(new_score)
        await session.commit()


async def get_extremum_elos_test(test_id: int) -> tuple[int, int]:
    async with get_database_context() as session:
        min_elo = await session.execute(
            select(ScoreDocumentTest.elo)
            .where(ScoreDocumentTest.test_id == test_id)
            .order_by(asc(ScoreDocumentTest.elo))
            .limit(1)
        )
        max_elo = await session.execute(
            select(ScoreDocumentTest.elo)
            .where(ScoreDocumentTest.test_id == test_id)
            .order_by(desc(ScoreDocumentTest.elo))
            .limit(1)
        )
        return min_elo.scalar(), max_elo.scalar()


async def update_test_scores(test_id: int) -> None:
    async with get_database_context() as session:
        min_elo, max_elo = await get_extremum_elos_test(test_id)

        value = (ScoreDocumentTest.elo - min_elo) / (max_elo - min_elo) * 20 if max_elo != min_elo else 10
        await session.execute(
            update(ScoreDocumentTest).where(ScoreDocumentTest.test_id == test_id).values(
                score=value
            )
        )


async def get_test_document_elo(
        document_id: int, test_id: int
) -> float | None:
    async with get_database_context() as session:
        score_entry = await session.execute(
            select(ScoreDocumentTest.elo)
            .where(
                ScoreDocumentTest.document_id == document_id,
                ScoreDocumentTest.test_id == test_id
            )
        )
        return score_entry.scalar_one_or_none()


async def set_test_document_elo(
        document_id: int, test_id: int, elo: float
) -> None:
    async with get_database_context() as session:
        score = (await session.execute(
            select(ScoreDocumentTest)
            .where(
                ScoreDocumentTest.document_id == document_id,
                ScoreDocumentTest.test_id == test_id
            )
        )).scalar_one_or_none()

        if score is None:
            score = ScoreDocumentTest(
                document_id=document_id,
                test_id=test_id,
                elo=elo
            )
        else:
            score.elo = elo

        session.add(score)
        await session.commit()


# duels function
async def id_of_existing_duel_test(
        document_a_id: int,
        document_b_id: int,
        test_id: int
) -> Optional[int]:
    async with get_database_context() as session:
        duels = await session.execute(
            select(HistoriqueDuelTest.id).where(
                and_(
                    HistoriqueDuelTest.document_1_id == document_a_id,
                    HistoriqueDuelTest.document_2_id == document_b_id,
                    HistoriqueDuelTest.test_id == test_id,
                )
            )
        )

        return duels.scalar_one_or_none()


async def add_test_duel_to_history(
        document_a_id: int,
        document_b_id: int,
        test_id: int,
        winner_id: Optional[int] = None,
        task_id: Optional[int] = None
) -> int:
    async with get_database_context() as session:
        duel = HistoriqueDuelTest(
            document_1_id=document_a_id,
            document_2_id=document_b_id,
            winner_id=winner_id,
            test_id=test_id,
            task_id=task_id,
            timestamp_duel=datetime.now()
        )
        session.add(duel)
        await session.commit()
        await session.refresh(duel)
        return duel.id


async def get_number_of_test_duels_associated_to_task(task_id: int):
    async with get_database_context() as session:
        number_of_duels = (await session.execute(
            select(func.count(HistoriqueDuelTest.id)).where(HistoriqueDuelTest.task_id == task_id)
        )).scalar()

        return number_of_duels


async def get_test_duels_associated_to_task_to_do(task_id: int):
    async with get_database_context() as session:
        duels = (await session.execute(
            select(HistoriqueDuelTest.id).where(
                HistoriqueDuelTest.task_id == task_id, HistoriqueDuelTest.done.isnot(True),
                HistoriqueDuelTest.has_failed.isnot(True)
            ).order_by(HistoriqueDuelTest.id)
        )).scalars().all()

        return duels


async def delete_test_duel(duel_id: int):
    async with get_database_context() as session:
        await session.execute(
            delete(HistoriqueDuelTest).where(HistoriqueDuelTest.id == duel_id)
        )


async def get_failed_test_duels_for_task(task_id: int):
    async with get_database_context() as session:
        duels = (await session.execute(
            select(HistoriqueDuelTest.id).where(
                HistoriqueDuelTest.task_id == task_id, HistoriqueDuelTest.done.isnot(True),
                HistoriqueDuelTest.has_failed.is_(True)
            ).order_by(HistoriqueDuelTest.id)
        )).scalars().all()

        return duels


async def get_test_duel(duel_id: int) -> Optional[HistoriqueDuelTest]:
    async with get_database_context() as session:
        duel = (await session.execute(
            select(HistoriqueDuelTest).where(HistoriqueDuelTest.id == duel_id).options(
                selectinload(HistoriqueDuelTest.test_criterion),
                selectinload(HistoriqueDuelTest.document_1),
                selectinload(HistoriqueDuelTest.document_2)
            )
        )).scalar_one_or_none()

        return duel


async def mark_test_duel_as_failed(duel_id: int) -> None:
    async with get_database_context() as session:
        duel = await session.execute(
            select(HistoriqueDuelTest).where(HistoriqueDuelTest.id == duel_id)
        )
        duel = duel.scalar_one_or_none()

        if duel is None:
            raise ValueError(f"No duel found with id {duel_id}")

        duel.has_failed = True
        await session.commit()


async def mark_test_duel_as_done(duel_id: int, winner_id: int) -> None:
    async with get_database_context() as session:
        duel = await session.execute(
            select(HistoriqueDuelTest).where(HistoriqueDuelTest.id == duel_id)
        )
        duel = duel.scalar_one_or_none()

        if duel is None:
            raise ValueError(f"No duel found with id {duel_id}")

        if winner_id not in [None, duel.document_1_id, duel.document_2_id]:
            raise ValueError("Winner ID should be doc 1 or doc 2")

        duel.done = True
        duel.failed = False
        duel.winner_id = winner_id
        await session.commit()
