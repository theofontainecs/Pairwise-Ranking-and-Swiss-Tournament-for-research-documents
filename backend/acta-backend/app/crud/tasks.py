from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy import select

from database.models import TournamentTask, InsertionTask, TestTask, Document
from app.schemas.tasks import TournamentTaskCreate, TestTaskCreate


async def get_tasks(done: bool, db: AsyncSession):
    tournament_tasks = await get_tournament_tasks(done, db)
    insertion_tasks = await get_insertion_tasks(done, db)
    test_tasks = await get_test_tasks(done, db)
    tasks = {
        "tournament_tasks": tournament_tasks,
        "insertion_tasks": insertion_tasks,
        "test_tasks": test_tasks
    }
    return tasks


async def get_tournament_tasks(done: bool, db: AsyncSession):
    query = select(TournamentTask).where(TournamentTask.done == done if done is None else True)
    result = await db.execute(query)
    tasks = result.scalars().all()
    return [
        {
            "id": task.id,
            "name": task.name,
            "description": task.description,
            "creation_date": task.creation_date,
            "done": task.done,
            "criterion_id": task.criterion_id
        }
        for task in tasks
    ]


async def create_tournament_task(nb_round: int, tournament_task: TournamentTaskCreate, db: AsyncSession):
    new_tournament_tasks = []
    for i in range(nb_round):
        new_tournament_task = TournamentTask(
            name=f"{tournament_task.name} - round n°{i + 1}", description="tournament",
            criterion_id=tournament_task.criterion_id
        )
        db.add(new_tournament_task)
        await db.commit()
        await db.refresh(new_tournament_task)
        new_tournament_tasks.append(new_tournament_task)
    return new_tournament_tasks


async def get_insertion_tasks(done: bool, db: AsyncSession):
    query = select(InsertionTask).where(InsertionTask.done == done if done is None else True)
    result = await db.execute(query)
    tasks = result.scalars().all()
    return [
        {
            "id": task.id,
            "name": task.name,
            "description": task.description,
            "creation_date": task.creation_date,
            "done": task.done,
            "document_id": task.document_id
        }
        for task in tasks
    ]


async def create_insertion_task(document_id: int, db: AsyncSession):
    query = select(Document.url).where(Document.id == document_id)
    result = await db.execute(query)
    url = result.scalars().first()
    new_insertion_task = InsertionTask(
        name=f"insertion du document d'id : {document_id}", description=url, document_id=document_id
    )
    db.add(new_insertion_task)
    await db.commit()
    await db.refresh(new_insertion_task)
    return new_insertion_task


async def get_test_tasks(done: bool, db: AsyncSession):
    query = select(TestTask).where(TestTask.done == done if done is None else True)
    result = await db.execute(query)
    tasks = result.scalars().all()
    return [
        {
            "id": task.id,
            "name": task.name,
            "description": task.description,
            "creation_date": task.creation_date,
            "done": task.done,
            "test_id": task.test_id
        }
        for task in tasks
    ]


async def create_test_task(nb_round: int, test_task: TestTaskCreate, db: AsyncSession):
    new_test_tasks = []
    for i in range(nb_round):
        new_test_task = TestTask(
            name=f"{test_task.name} - round n°{i + 1}", description="test criterion", test_id=test_task.test_id
        )
        db.add(new_test_task)
        await db.commit()
        await db.refresh(new_test_task)
        new_test_tasks.append(new_test_task)
    return new_test_tasks
