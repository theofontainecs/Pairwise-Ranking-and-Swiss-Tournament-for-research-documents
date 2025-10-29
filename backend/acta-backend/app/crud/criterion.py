from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from typing import Optional, Sequence

from database.models import Criterion
from app.schemas import criterion as criterion_schema


async def get_criteria(db: AsyncSession, offset: int = 0, limit: int = 100) -> Sequence[Criterion]:
    """
    Get all criteria from the database.
    """
    result = await db.execute(select(Criterion).offset(offset).limit(limit))
    return result.scalars().all()


async def get_criterion(db: AsyncSession, criterion_id: int) -> Optional[Criterion]:
    """
    Get a specific criterion by id.
    """
    result = await db.execute(select(Criterion).filter(Criterion.id == criterion_id))
    return result.scalar_one_or_none()


async def create_criterion(
        db: AsyncSession, criterion: criterion_schema.CriterionCreate
) -> Criterion:
    """
    Create a new criterion in the database.
    """
    db_criterion = Criterion(
        alias=criterion.alias,
        name=criterion.name,
        prompt_system=criterion.prompt_system,
        prompt_user=criterion.prompt_user,
    )
    try:
        db.add(db_criterion)
        await db.commit()
        await db.refresh(db_criterion)
        return db_criterion
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Criterion with alias {criterion.alias} already exists",
        )


async def update_criterion(
        db: AsyncSession, criterion_id: int, criterion: criterion_schema.CriterionUpdate
) -> Optional[Criterion]:
    """
    Update an existing criterion in the database.
    """
    db_criterion = await get_criterion(db, criterion_id)
    if not db_criterion:
        return None

    update_data = criterion.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_criterion, key, value)

    try:
        await db.commit()
        await db.refresh(db_criterion)
        return db_criterion
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Criterion with alias {criterion.alias} already exists",
        )


async def delete_criterion(db: AsyncSession, criterion_id: int) -> bool:
    """
    Delete a criterion from the database.
    """
    db_criterion = await get_criterion(db, criterion_id)
    if not db_criterion:
        return False

    await db.delete(db_criterion)
    await db.commit()
    return True
