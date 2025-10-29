from math import ceil
from typing import Sequence

from sqlalchemy.sql.expression import distinct

from app.schemas.documents import DocumentSearchParams, DocumentResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from database.models import (
    Document,
    ScoreDocument,
    Publication,
    PublicationsTags,
    Tags,
    Criterion,
    WeightCriterion,
    Weighting,
)
from sqlalchemy.orm import selectinload

from app.schemas.response import ResponseList, Pagination
from app.utils.format_document import format_document


async def get_documents_with_ponderation(
        params: DocumentSearchParams, session: AsyncSession
) -> ResponseList:
    """
    Get documents with ponderation based on the provided parameters.
    """
    # Build the query for calculating the weighted average score
    subquery = (
        select(
            ScoreDocument.document_id,
            (func.sum(ScoreDocument.score * WeightCriterion.weight) / func.sum(WeightCriterion.weight)).label(
                "weighted_score"
            )
        )
        .join(Criterion, Criterion.id == ScoreDocument.criterion_id)
        .join(WeightCriterion, WeightCriterion.criterion_id == Criterion.id)
        .join(Weighting, Weighting.id == WeightCriterion.weighting_id)
        .where(
            and_(
                Weighting.id == params.weighting_id,
                Criterion.id.not_in(
                    params.disabled_criteria
                ),
                ScoreDocument.score.isnot(None)
            )
        )
        .group_by(ScoreDocument.document_id)
        .subquery()
    )

    document_query = (
        select(Document, Publication,  subquery.c.weighted_score) #PublicationsTags.tag_id,
        .join(Publication, Publication.id == Document.id_publication)
        .join(subquery, subquery.c.document_id == Document.id)
        #.join(PublicationsTags, PublicationsTags.publication_id == Publication.id)
        .where(
            and_(
                func.upper(Document.title).like(f"%{params.query.upper()}%") if params.query else True,
                Publication.year >= params.start_year if params.start_year else True,
                Publication.year <= params.end_year if params.end_year else True,
                #or_(*[(PublicationsTags.tag_id == tag_id) for tag_id in params.tags]) if params.tags else True,
                or_(*[func.array_to_string(Publication.organisms, ',').ilike(f"%{org}%") for org in params.organisms]) if params.organisms else True
            )
        )
        .options(
            selectinload(
                Document.scores.and_(
                    ScoreDocument.criterion_id.in_(
                        select(WeightCriterion.criterion_id).where(
                            and_(
                                WeightCriterion.weighting_id == params.weighting_id,
                                WeightCriterion.criterion_id.not_in(
                                    params.disabled_criteria
                                )
                            )
                        )
                    )
                )
            ).selectinload(ScoreDocument.criterion),
        )
        .order_by(subquery.c.weighted_score.desc())
        .limit(params.limit)
        .offset(params.offset)
    )

    number_of_documents = (
        await session.execute(
            select(
                func.count(distinct(ScoreDocument.document_id))
            )
        )).scalar_one()

    results = await session.execute(document_query)
    documents = results.all()

    return ResponseList(
        data=[
            format_document(
                document[0], document[1], document[2]
            )
            for document in documents
        ],
        pagination=Pagination(
            total=ceil(number_of_documents / params.limit),
            current=params.offset // params.limit
        )
    )


async def get_document_with_ponderation(
        document_id: int, weighting_id: int, session: AsyncSession
) -> DocumentResponse | None:
    """
    Get a specific document by its ID with ponderation.
    """
    # Build the query for calculating the weighted average score
    subquery = (
        select(
            ScoreDocument.document_id,
            (func.sum(ScoreDocument.score * WeightCriterion.weight) / func.sum(WeightCriterion.weight)).label(
                "weighted_score"
            )
        )
        .join(Criterion, Criterion.id == ScoreDocument.criterion_id)
        .join(WeightCriterion, WeightCriterion.criterion_id == Criterion.id)
        .join(Weighting, Weighting.id == WeightCriterion.weighting_id)
        .where(Weighting.id == weighting_id if weighting_id else True)
        .group_by(ScoreDocument.document_id)
        .subquery()
    )

    # Main query to fetch documents with metadata, publication, and weighted score
    document_query = (
        select(Document, Publication, subquery.c.weighted_score)
        .join(Publication, Publication.id == Document.id_publication)
        .join(subquery, subquery.c.document_id == Document.id)
        .options(
            selectinload(Document.scores).selectinload(ScoreDocument.criterion),
        )
        .where((Document.id == document_id))
    )

    document = (await session.execute(document_query)).first()

    if not document:
        return None

    return format_document(document[0], document[1], document[2])


async def get_documents_short(query: str, limit: int, session: AsyncSession) -> Sequence[Document]:
    document_query = (select(Document)
                      .join(ScoreDocument, isouter=True)
                      .distinct()
                      .where(
        and_(
            or_(
                Document.title.ilike(f"%{query}%"),
                Document.url.ilike(f"%{query}%"),
            ),
            ScoreDocument.document_id.isnot(None),
            Document.file_type == 'pdf',
            Document.content.isnot(None)
        )
    ).limit(limit))

    results = await session.execute(document_query)
    return results.scalars().all()
