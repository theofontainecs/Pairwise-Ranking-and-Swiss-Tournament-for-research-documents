from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy import select
from itertools import chain

from database.models import Tags, Publication
from app.schemas.tags import Tag as TagSchema, ParamType


async def get_tags(type: ParamType, db: AsyncSession):
    query = select(Tags).where(Tags.type == type if type else True)
    result = await db.execute(query)
    tags = result.scalars().all()
    return [
        TagSchema.model_validate(tag)
        for tag in tags
    ]

async def get_organisms(db: AsyncSession):
    query = select(Publication.organisms).distinct()
    result = await db.execute(query)
    organisms = result.scalars().all()
    organism_list = list(chain.from_iterable(filter(None, organisms)))
    split_organisms = []
    for org in organism_list:
        if isinstance(org, str):
            parts = [part.strip() for part in org.split(';')]
            split_organisms.extend(parts)
    return sorted(set(filter(None, split_organisms)))