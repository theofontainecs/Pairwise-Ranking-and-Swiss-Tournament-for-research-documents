from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from database import get_database
from app.schemas import criterion as criterion_schema
from app.crud import criterion as criterion_crud

router = APIRouter(
    prefix="/api/criteria",
    tags=["criteria"],
    responses={404: {"description": "Not found"}},
)


@router.get("", response_model=List[criterion_schema.Criterion])
async def get_criteria(offset: int = 0, limit: int = 100, db: AsyncSession = Depends(get_database)):
    """
    Get all criteria.
    """
    criteria = await criterion_crud.get_criteria(db, offset=offset, limit=limit)
    return criteria


@router.post("", response_model=criterion_schema.Criterion, status_code=status.HTTP_201_CREATED)
async def create_criterion(
        criterion: criterion_schema.CriterionCreate, db: AsyncSession = Depends(get_database)
):
    """
    Create a new criterion.
    """
    return await criterion_crud.create_criterion(db=db, criterion=criterion)


@router.get("/{criterion_id}", response_model=criterion_schema.Criterion)
async def get_criterion(criterion_id: int, db: AsyncSession = Depends(get_database)):
    """
    Get a specific criterion by ID.
    """
    db_criterion = await criterion_crud.get_criterion(db, criterion_id=criterion_id)
    if db_criterion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criterion not found",
        )
    return db_criterion


@router.put("/{criterion_id}", response_model=criterion_schema.Criterion)
async def update_criterion(
        criterion_id: int,
        criterion: criterion_schema.CriterionUpdate,
        db: AsyncSession = Depends(get_database)
):
    """
    Update a specific criterion.
    """
    db_criterion = await criterion_crud.update_criterion(db, criterion_id=criterion_id, criterion=criterion)
    if db_criterion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criterion not found",
        )
    return db_criterion


@router.delete("/{criterion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_criterion(criterion_id: int, db: AsyncSession = Depends(get_database)):
    success = await criterion_crud.delete_criterion(db, criterion_id=criterion_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criterion not found",
        )
