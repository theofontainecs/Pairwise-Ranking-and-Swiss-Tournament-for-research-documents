from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from typing import Optional, Sequence

from database.models import TestCriterion, Criterion
from app.schemas import test_criterion as test_criterion_schema


async def get_test_criteria(db: AsyncSession, offset: int = 0, limit: int = 100) -> Sequence[TestCriterion]:
    """
    Get all test criteria from the database.
    """
    result = await db.execute(select(TestCriterion).offset(offset).limit(limit))
    return result.scalars().all()


async def get_test_criterion(db: AsyncSession, test_criterion_id: int) -> Optional[TestCriterion]:
    """
    Get a specific test criterion by id.
    """
    result = await db.execute(select(TestCriterion).filter(TestCriterion.id == test_criterion_id))
    return result.scalar_one_or_none()


async def create_test_criterion(
        db: AsyncSession, test_criterion: test_criterion_schema.TestCriterionCreate
) -> TestCriterion:
    """
    Create a new test criterion in the database.
    """
    # First verify that the base criterion exists
    result = await db.execute(select(Criterion).filter(Criterion.id == test_criterion.criterion_id))
    base_criterion = result.scalar_one_or_none()
    if not base_criterion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Base criterion with ID {test_criterion.criterion_id} not found",
        )

    # Create the test criterion
    db_test_criterion = TestCriterion(
        criterion_id=test_criterion.criterion_id,
        name=test_criterion.name,
        prompt_system=test_criterion.prompt_system,
        prompt_user=test_criterion.prompt_user,
    )

    try:
        db.add(db_test_criterion)
        await db.commit()
        await db.refresh(db_test_criterion)
        return db_test_criterion
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Test criterion couldn't be created, check that all fields are valid and unique",
        )


async def update_test_criterion(
        db: AsyncSession, test_criterion_id: int, test_criterion: test_criterion_schema.TestCriterionUpdate
) -> Optional[TestCriterion]:
    """
    Update an existing test criterion in the database.
    """
    db_test_criterion = await get_test_criterion(db, test_criterion_id)
    if not db_test_criterion:
        return None

    # If updating the criterion_id, verify the base criterion exists
    if test_criterion.criterion_id is not None:
        result = await db.execute(select(Criterion).filter(Criterion.id == test_criterion.criterion_id))
        base_criterion = result.scalar_one_or_none()
        if not base_criterion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Base criterion with ID {test_criterion.criterion_id} not found",
            )

    update_data = test_criterion.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_test_criterion, key, value)

    try:
        await db.commit()
        await db.refresh(db_test_criterion)
        return db_test_criterion
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update test criterion",
        )


async def delete_test_criterion(db: AsyncSession, test_criterion_id: int) -> bool:
    """
    Delete a test criterion from the database.
    """
    db_test_criterion = await get_test_criterion(db, test_criterion_id)
    if not db_test_criterion:
        return False

    await db.delete(db_test_criterion)
    await db.commit()
    return True
