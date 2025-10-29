from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_
import sqlalchemy.orm
from sqlalchemy.exc import IntegrityError
from database.models import (
    Weighting as WeightingModel,
    WeightCriterion as WeightModel,
)
from app.schemas.weighting import WeightingCreate, WeightingUpdate, Weighting


async def get_weighting(weighting_id: int, session: AsyncSession) -> Weighting | None:
    """
    Retrieve a specific weighting by its ID.
    """
    query = select(WeightingModel).options(
        sqlalchemy.orm.selectinload(WeightingModel.weights)
    ).where(
        WeightingModel.id == weighting_id
    )
    result = await session.execute(query)
    return result.scalar()


async def get_weightings(
        offset: int, limit: int, session: AsyncSession
) -> Sequence[Weighting]:
    """
    Retrieve a list of weightings with pagination.
    Returns weightings ordered by creation date descending.
    """
    query = (
        select(WeightingModel)
        .options(sqlalchemy.orm.selectinload(WeightingModel.weights))
        .order_by(WeightingModel.id.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await session.execute(query)
    return result.scalars().all()


async def create_weighting(data: WeightingCreate, session: AsyncSession) -> Weighting:
    """
    Create a new weighting.
    """
    new_weighting = WeightingModel(name=data.name)
    session.add(new_weighting)
    await session.commit()
    await session.refresh(new_weighting)

    for weight in data.weights:
        new_weight = WeightModel(
            criterion_id=weight.criterion_id,
            weight=weight.weight,
            weighting_id=new_weighting.id,
        )
        session.add(new_weight)
    await session.commit()

    query = select(WeightingModel).options(
        sqlalchemy.orm.selectinload(WeightingModel.weights)
    ).where(WeightingModel.id == new_weighting.id)

    inserted_weighting = await session.execute(query)

    return inserted_weighting.scalar()


async def patch_weighting(
        weighting_id: int, data: WeightingUpdate, session: AsyncSession
) -> Weighting | None:
    """
    Partially update an existing weighting by its ID.
    Handles weight updates, additions, and removals.
    """
    try:
        query = select(WeightingModel).where(WeightingModel.id == weighting_id)
        result = await session.execute(query)
        existing_weighting = result.scalar()

        if not existing_weighting:
            return None

        if data.name is not None:
            existing_weighting.name = data.name

        if data.weights is not None:
            # Delete existing weights that are not in the update
            new_criterion_ids = {w.criterion_id for w in data.weights}
            delete_query = delete(WeightModel).where(
                and_(
                    WeightModel.weighting_id == weighting_id,
                    WeightModel.criterion_id.notin_(new_criterion_ids)
                )
            )
            await session.execute(delete_query)

            # Update or create weights
            for weight in data.weights:
                weight_query = select(WeightModel).where(
                    WeightModel.weighting_id == weighting_id,
                    WeightModel.criterion_id == weight.criterion_id,
                )
                weight_result = await session.execute(weight_query)
                existing_weight = weight_result.scalar()

                if existing_weight:
                    existing_weight.weight = weight.weight
                else:
                    new_weight = WeightModel(
                        criterion_id=weight.criterion_id,
                        weight=weight.weight,
                        weighting_id=weighting_id,
                    )
                    session.add(new_weight)

            await session.commit()
    except IntegrityError:
        await session.rollback()
        return None

    # Reload the weighting with its updated weights
    query = (
        select(WeightingModel)
        .options(sqlalchemy.orm.selectinload(WeightingModel.weights))
        .where(WeightingModel.id == existing_weighting.id)
    )
    result = await session.execute(query)
    return result.scalar()


async def delete_weighting(weighting_id: int, session: AsyncSession) -> bool:
    """
    Delete a weighting by its ID.
    Uses a transaction to ensure atomic deletion of weighting and its weights.
    """
    try:
        query = select(WeightingModel).where(WeightingModel.id == weighting_id)
        result = await session.execute(query)
        existing_weighting = result.scalar()

        if not existing_weighting:
            return False

        # Delete associated weights first
        delete_weights_query = delete(WeightModel).where(
            WeightModel.weighting_id == weighting_id
        )
        await session.execute(delete_weights_query)

        # Delete the weighting
        await session.delete(existing_weighting)

        await session.commit()

        return True
    except IntegrityError:
        return False
