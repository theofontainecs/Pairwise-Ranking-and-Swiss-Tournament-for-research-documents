from database import get_database_context
from database.models import Criterion
from sqlalchemy import select


async def get_criterion_id_from_alias(alias: str) -> int:
    async with get_database_context() as session:
        criterion = await session.execute(
            select(Criterion).where(Criterion.alias == alias)
        )
        criterion = criterion.scalar_one_or_none()

        if criterion is None:
            raise ValueError(f"Unknown criterion alias: {alias}")

        return criterion.id


async def get_all_criteria() -> list[Criterion]:
    async with get_database_context() as session:
        criteria = await session.execute(select(Criterion))
        return criteria.scalars().all()


async def get_criterion(criterion_id: int) -> Criterion:
    async with get_database_context() as session:
        criterion = await session.execute(
            select(Criterion).where(Criterion.id == criterion_id)
        )
        criterion = criterion.scalar_one_or_none()

        if criterion is None:
            raise ValueError(f"Unknown criterion id: {criterion_id}")

        return criterion
