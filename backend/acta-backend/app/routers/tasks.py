from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_database
from app.schemas.tasks import TestTaskCreate, TournamentTaskCreate
import app.crud.tasks as crud


router = APIRouter(
    prefix="/api/tasks",
    tags=["tasks"],
    responses={404: {"description": "Not found"}},
)

@router.get("")
async def get_tasks(done: bool | None=None,  db: AsyncSession = Depends(get_database)):
    return await crud.get_tasks(done, db)

@router.get("/tournament")
async def get_tournament_tasks(done: bool | None=None,  db: AsyncSession = Depends(get_database)):
    return await crud.get_tournament_tasks(done, db)

@router.post("/tournament")
async def create_tournament_task(
    tournament_task: TournamentTaskCreate,
    nb_round: int = 1,
    db: AsyncSession = Depends(get_database)):
    return await crud.create_tournament_task(nb_round, tournament_task, db)

@router.get("/insertion")
async def get_insertion_tasks(done: bool | None=None,  db: AsyncSession = Depends(get_database)):
    return await crud.get_insertion_tasks(done, db)

@router.post("/insertion")
async def create_insertion_task(
    document_id: int,
    db: AsyncSession = Depends(get_database)):
    return await crud.create_insertion_task(document_id, db)

@router.get("/test")
async def get_test_tasks(done: bool | None=None,  db: AsyncSession = Depends(get_database)):
    return await crud.get_test_tasks(done, db)

@router.post("/test")
async def create_test_task(
    test_task: TestTaskCreate,
    nb_round: int = 1,
    db: AsyncSession = Depends(get_database)
    ):
    return await crud.create_test_task(nb_round, test_task, db)