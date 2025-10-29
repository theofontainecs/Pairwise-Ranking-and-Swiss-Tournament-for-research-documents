from sqlalchemy.sql.expression import and_

from cron.controller.documents import insert_documents
from database import get_database_context
from sqlalchemy import select
from database.models import Publication, Tags, PublicationsTags


async def import_publication(publication: dict) -> int | None:
    async with get_database_context() as session:
        existing_publication = (await session.execute(
            select(Publication).where(Publication.original_id == publication['id'])
        )).scalar_one_or_none()

        if existing_publication is None:
            new_publication = Publication(
                original_id=publication['id'],
                title=publication['titre'],
                year=int(publication['anneePublication']),
                description=publication['description'],
                organisms=publication['nomOrganisme'],
                publisher=publication['publicateur'],
                authors=publication['auteurs'],
            )
            session.add(new_publication)
            await session.commit()
            await session.refresh(new_publication)
            publication_id = new_publication.id
        else:
            publication_id = existing_publication.id

        for tag in publication["enrichissementPath"]:
            split_tag = tag.split("/", 1)
            if len(split_tag) == 2:
                tag_id = await insert_tag_if_not_exist(split_tag[0], split_tag[1])
                await add_tag_to_publication(tag_id, publication_id)

        if publication["documents"]:
            await insert_documents(publication["documents"], publication_id)

        return publication_id


async def insert_tag_if_not_exist(tag_type: str, tag_name: str) -> int:
    async with get_database_context() as session:
        existing_tag = (await session.execute(
            select(Tags).where(and_(Tags.type == tag_type, Tags.name == tag_name))
        )).scalar_one_or_none()

        if existing_tag is None:
            new_tag = Tags(
                type=tag_type,
                name=tag_name
            )
            session.add(new_tag)
            await session.commit()
            await session.refresh(new_tag)
            return new_tag.id

        return existing_tag.id


async def add_tag_to_publication(tag_id: int, publication_id: int) -> None:
    async with get_database_context() as session:
        existing_relation = (await session.execute(
            select(PublicationsTags).where(
                and_(PublicationsTags.publication_id == publication_id, PublicationsTags.tag_id == tag_id)
            )
        )).scalar_one_or_none()

        if existing_relation is None:
            new_relation = PublicationsTags(
                publication_id=publication_id,
                tag_id=tag_id
            )

            session.add(new_relation)
            await session.commit()
