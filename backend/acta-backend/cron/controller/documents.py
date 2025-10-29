import dateutil.parser
from sqlalchemy.sql.expression import desc, and_, delete, or_
from sqlalchemy.sql.functions import func

from database.models import Document, ScoreDocument, HistoriqueDuel
from database import get_database_context
from typing import Optional, Sequence
from sqlalchemy import select, update
from cron.utils.type_finder import determine_document_type


async def insert_documents(documents: list[dict[str, str]], publication_id: int):
    async with get_database_context() as session:
        documents_to_insert = []
        for document in documents:
            existing_documents = (await session.execute(
                select(Document.id).where(
                    and_(
                        Document.id_publication == publication_id,
                        Document.url == (("https://rd-agri.fr" + document['url']) if document['url'].startswith("/")
                                         else document['url'])
                    )
                )
            )).scalars().all()

            if len(existing_documents) == 0:
                documents_to_insert.append(
                    Document(
                        id_publication=publication_id,
                        url=
                        ("https://rd-agri.fr" + document['url']) if document['url'].startswith("/")
                        else document['url'],
                        title=document['titre'],
                        created_at=dateutil.parser.parse(document['dateCreation']) if document[
                            'dateCreation'] else None,
                        file_type=determine_document_type(document["url"])
                    )
                )

        session.add_all(documents_to_insert)
        await session.commit()


async def get_document_content(document_id: int) -> Optional[str]:
    async with get_database_context() as session:
        document = await session.execute(
            select(Document.content).where(Document.id == document_id)
        )
        result = document.scalar_one_or_none()
        return result


async def get_documents_count_by_origin():
    async with get_database_context() as session:
        counts = (await session.execute(
            select(
                func.split_part(func.split_part(Document.url, "://", 2), "/", 1).label("origin"),
                func.count()
            ).where(
                Document.file_type == 'pdf'
            ).group_by(
                "origin"
            ).order_by(
                desc(func.count())
            )
        )).all()

        return counts


async def get_number_of_pdfs() -> int:
    async with get_database_context() as session:
        count = (await session.execute(
            select(func.count()).where(Document.file_type == 'pdf')
        )).scalar_one()
        return count


async def get_pdfs_from_website(base_url: str) -> Sequence[Document]:
    print(base_url)
    async with get_database_context() as session:
        document = await session.execute(
            select(Document.id).where(and_(Document.url.like(f"%{base_url}%"), Document.file_type == 'pdf'))
        )
        return document.scalars().all()


async def mark_document_as_tournament(documents_id: list[int], tournament_document: bool = True) -> None:
    async with get_database_context() as session:
        await session.execute(
            update(Document).where(Document.id.in_(documents_id)).values(tournament_document=tournament_document)
        )
        await session.commit()


async def replace_tournament_document(
        document_id: int
) -> None:
    async with get_database_context() as session:
        new_document_id = (await session.execute(
            select(Document.id).where(
                and_(
                    Document.tournament_document.is_(False),
                    Document.file_type == 'pdf',
                )
            ).order_by(func.random()).limit(1)
        )).scalar_one()
        await session.execute(
            update(Document).where(Document.id == new_document_id).values(tournament_document=True)
        )
        await session.execute(
            update(Document).where(Document.id == document_id).values(tournament_document=False)
        )
        await session.commit()


async def get_document_without_content(number: int = 1, tournament_document: bool = False,
                                       removed_ids: Optional[list[int]] = None) -> Sequence[Document]:
    async with get_database_context() as session:
        documents = await session.execute(
            select(Document).where(
                and_(
                    Document.content.is_(None),
                    Document.file_type == 'pdf',
                    (Document.tournament_document == tournament_document) if tournament_document else True,
                    (Document.id.notin_(removed_ids)) if removed_ids else True
                )
            ).order_by(func.random()).limit(number)
        )
        return documents.scalars().all()


async def add_content_to_document(
        document_id: int, ocr_content: str
) -> None:
    async with get_database_context() as session:
        await session.execute(
            update(Document).where(Document.id == document_id).values(content=ocr_content)
        )
        await session.commit()


async def get_tournament_document_ids():
    async with get_database_context() as session:
        document_ids = (await session.execute(
            select(Document.id).where(Document.tournament_document.is_(True))
        )).scalars().all()

        return document_ids


async def mark_document_unavailable(
        document_id: int
) -> None:
    async with get_database_context() as session:
        await session.execute(
            update(Document).where(Document.id == document_id).values(file_type='unavailable')
        )
        await session.commit()


async def mark_document_as_too_long(
        document_id: int
) -> None:
    async with get_database_context() as session:
        await session.execute(
            update(Document).where(Document.id == document_id).values(file_type='too_long')
        )
        await session.execute(
            delete(ScoreDocument).where(ScoreDocument.document_id == document_id)
        )
        await session.execute(
            delete(HistoriqueDuel).where(
                or_(
                    HistoriqueDuel.document_1_id == document_id,
                    HistoriqueDuel.document_2_id == document_id
                )
            )
        )
        await session.commit()
