from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from database import get_database
from app.schemas import test_criterion as test_criterion_schema
from app.crud import test_criterion as test_criterion_crud

router = APIRouter(
    prefix="/api/test/criteria",
    tags=["test_criteria"],
    responses={404: {"description": "Not found"}},
)


@router.get("", response_model=List[test_criterion_schema.TestCriterion])
async def get_test_criteria(offset: int = 0, limit: int = 100, db: AsyncSession = Depends(get_database)):
    """
    Get all test criteria.
    """
    test_criteria = await test_criterion_crud.get_test_criteria(db, offset=offset, limit=limit)
    return test_criteria


@router.post("", response_model=test_criterion_schema.TestCriterion, status_code=status.HTTP_201_CREATED)
async def create_test_criterion(
        test_criterion: test_criterion_schema.TestCriterionCreate, db: AsyncSession = Depends(get_database)
):
    """
    Create a new test criterion.
    """
    return await test_criterion_crud.create_test_criterion(db=db, test_criterion=test_criterion)


@router.get("/{test_criterion_id}", response_model=test_criterion_schema.TestCriterion)
async def get_test_criterion(test_criterion_id: int, db: AsyncSession = Depends(get_database)):
    """
    Get a specific test criterion by ID.
    """
    db_test_criterion = await test_criterion_crud.get_test_criterion(db, test_criterion_id=test_criterion_id)
    if db_test_criterion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test criterion not found",
        )
    return db_test_criterion


@router.put("/{test_criterion_id}", response_model=test_criterion_schema.TestCriterion)
async def update_test_criterion(
        test_criterion_id: int,
        test_criterion: test_criterion_schema.TestCriterionUpdate,
        db: AsyncSession = Depends(get_database),
):
    """
    Update a specific test criterion.
    """
    db_test_criterion = await test_criterion_crud.update_test_criterion(
        db, test_criterion_id=test_criterion_id, test_criterion=test_criterion
    )
    if db_test_criterion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test criterion not found",
        )
    return db_test_criterion


@router.delete("/{test_criterion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_test_criterion(test_criterion_id: int, db: AsyncSession = Depends(get_database)):
    """
    Delete a specific test criterion.
    """
    success = await test_criterion_crud.delete_test_criterion(db, test_criterion_id=test_criterion_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test criterion not found",
        )
