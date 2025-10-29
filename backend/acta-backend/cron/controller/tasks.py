from typing import Optional

from sqlalchemy.orm import selectinload
from sqlalchemy.sql.expression import select, and_

from database import get_database_context
from database.models import TournamentTask, InsertionTask, TestTask, SelectedDocsTest


async def get_tournament_task(task_id: int) -> Optional[TournamentTask]:
    async with get_database_context() as session:
        task = (await session.execute(
            select(TournamentTask).where(TournamentTask.id == task_id).options(
                selectinload(TournamentTask.criterion)
            )
        )).scalar_one_or_none()

        return task


async def mark_tournament_task_as_done(task_id: int) -> None:
    async with get_database_context() as session:
        task = (await session.execute(
            select(TournamentTask).where(TournamentTask.id == task_id)
        )).scalar_one_or_none()

        if task is None:
            raise ValueError("Task does not exist")

        task.done = True
        await session.commit()


async def get_pending_tournament_tasks() -> list[int]:
    async with get_database_context() as session:
        tasks = (await session.execute(
            select(TournamentTask.id).where(TournamentTask.done.isnot(True)).order_by(TournamentTask.id)
        )).scalars().all()

        return tasks


async def get_insertion_task(task_id: int) -> Optional[InsertionTask]:
    async with get_database_context() as session:
        task = (await session.execute(
            select(InsertionTask).where(InsertionTask.id == task_id)
        )).scalar_one_or_none()

        return task


async def mark_insertion_task_as_started(task_id: int):
    async with get_database_context() as session:
        task = (await session.execute(
            select(InsertionTask).where(InsertionTask.id == task_id)
        )).scalar_one_or_none()

        if task is None:
            raise ValueError("Task does not exist")

        task.started = True
        await session.commit()


async def mark_insertion_task_as_done(task_id: int):
    async with get_database_context() as session:
        task = (await session.execute(
            select(InsertionTask).where(InsertionTask.id == task_id)
        )).scalar_one_or_none()

        if task is None:
            raise ValueError("Task does not exist")

        task.started = True
        task.done = True
        await session.commit()


async def get_pending_insertion_tasks() -> list[int]:
    async with get_database_context() as session:
        tasks = (await session.execute(
            select(InsertionTask.id).where(
                and_(InsertionTask.started.isnot(True), InsertionTask.done.isnot(True))
            ).order_by(InsertionTask.id)
        )).scalars().all()

        return tasks


async def get_test_task(task_id: int) -> Optional[TestTask]:
    async with get_database_context() as session:
        task = (await session.execute(
            select(TestTask).where(TestTask.id == task_id).options(
                selectinload(TestTask.test_criterion)
            )
        )).scalar_one_or_none()

        return task


async def get_pending_test_tasks():
    async with get_database_context() as session:
        tasks = (await session.execute(
            select(TestTask).where(TestTask.done.isnot(True)).order_by(TestTask.id)
        )).scalars().all()

        return tasks


async def get_test_documents(test_id: int):
    async with get_database_context() as session:
        documents = (await session.execute(
            select(SelectedDocsTest.document_id).where(SelectedDocsTest.test_id == test_id).order_by(
                SelectedDocsTest.document_id
            )
        )).scalars().all()

        return documents


async def mark_test_task_as_done(task_id: int) -> None:
    async with get_database_context() as session:
        task = (await session.execute(
            select(TestTask).where(TestTask.id == task_id)
        )).scalar_one_or_none()

        if task is None:
            raise ValueError("Task does not exist")

        task.done = True
        await session.commit()
