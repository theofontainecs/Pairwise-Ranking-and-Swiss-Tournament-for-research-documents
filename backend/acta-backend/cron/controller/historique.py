from datetime import datetime
from typing import Optional

from sqlalchemy.orm import selectinload
from sqlalchemy.sql.expression import and_, delete
from sqlalchemy.sql.functions import func

from database import get_database_context
from database.models import HistoriqueDuel
from sqlalchemy import select


async def add_duel_to_history(
        document_a_id: int,
        document_b_id: int,
        criterion_id: int,
        winner_id: Optional[int] = None,
        task_id: Optional[int] = None
) -> int:
    async with get_database_context() as session:
        duel = HistoriqueDuel(
            document_1_id=document_a_id,
            document_2_id=document_b_id,
            winner_id=winner_id,
            criterion_id=criterion_id,
            task_id=task_id,
            timestamp_duel=datetime.now()
        )
        session.add(duel)
        await session.commit()
        await session.refresh(duel)
        return duel.id


async def mark_duel_as_done(duel_id: int, winner_id: int) -> None:
    async with get_database_context() as session:
        duel = await session.execute(
            select(HistoriqueDuel).where(HistoriqueDuel.id == duel_id)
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


async def mark_duel_as_failed(duel_id: int) -> None:
    async with get_database_context() as session:
        duel = await session.execute(
            select(HistoriqueDuel).where(HistoriqueDuel.id == duel_id)
        )
        duel = duel.scalar_one_or_none()

        if duel is None:
            raise ValueError(f"No duel found with id {duel_id}")

        duel.has_failed = True
        await session.commit()


async def id_of_existing_duel(
        document_a_id: int,
        document_b_id: int,
        criterion_id: int
) -> Optional[int]:
    async with get_database_context() as session:
        duels = await session.execute(
            select(HistoriqueDuel.id).where(
                and_(
                    HistoriqueDuel.document_1_id == document_a_id,
                    HistoriqueDuel.document_2_id == document_b_id,
                    HistoriqueDuel.criterion_id == criterion_id,
                )
            )
        )

        return duels.scalar_one_or_none()


async def get_duel(duel_id: int) -> Optional[HistoriqueDuel]:
    async with get_database_context() as session:
        duel = (await session.execute(
            select(HistoriqueDuel).where(HistoriqueDuel.id == duel_id).options(
                selectinload(HistoriqueDuel.document_1),
                selectinload(HistoriqueDuel.document_2),
                selectinload(HistoriqueDuel.criterion)
            )
        )).scalar_one_or_none()

        return duel


async def get_number_of_duels_associated_to_task(task_id: int):
    async with get_database_context() as session:
        number_of_duels = (await session.execute(
            select(func.count(HistoriqueDuel.id)).where(HistoriqueDuel.task_id == task_id)
        )).scalar()

        return number_of_duels


async def get_duels_associated_to_task_to_do(task_id: int):
    async with get_database_context() as session:
        duels = (await session.execute(
            select(HistoriqueDuel.id).where(
                HistoriqueDuel.task_id == task_id, HistoriqueDuel.done.isnot(True),
                HistoriqueDuel.has_failed.isnot(True)
            ).order_by(HistoriqueDuel.id)
        )).scalars().all()

        return duels


async def get_failed_duels_for_task(task_id: int):
    async with get_database_context() as session:
        duels = (await session.execute(
            select(HistoriqueDuel.id).where(
                HistoriqueDuel.task_id == task_id, HistoriqueDuel.done.isnot(True),
                HistoriqueDuel.has_failed.is_(True)
            ).order_by(HistoriqueDuel.id)
        )).scalars().all()

        return duels


async def delete_duel(duel_id: int) -> None:
    async with get_database_context() as session:
        await session.execute(
            delete(HistoriqueDuel).where(HistoriqueDuel.id == duel_id)
        )
