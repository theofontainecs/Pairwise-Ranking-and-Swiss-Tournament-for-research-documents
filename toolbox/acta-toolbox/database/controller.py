import dateutil.parser
from sqlalchemy.exc import IntegrityError
from sqlalchemy import create_engine, func, desc

from .models import Base, Publication, Document
import dateutil
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.schema import CreateSchema
from utils.type_finder import determine_document_type
from dotenv import load_dotenv
from datetime import datetime
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def create_schemas_and_tables() -> None:
    """
    Create schemas and tables in the postgresql database
    """

    # check that schemas exist
    with engine.connect() as connection:
        connection.execute(CreateSchema("library", if_not_exists=True))
        connection.commit()

    #  Créer les tables
    Base.metadata.create_all(engine)
    print("Tables created")


def insert_publication(publication: dict[str, str]) -> int | None:
    """
    get publications in elasticsearch format and re
    """
    with Session(engine) as session:
        try:
            # Ajout de la publication
            publication_insert = Publication(
                id_original=publication['id'],
                title=publication['titre'],
                year=int(publication['anneePublication']),
                description=publication['description'],
                organisms=publication['nomOrganisme'],
                publisher=publication['publicateur'],
                authors=publication['auteurs'],
            )
            session.add(publication_insert)
            session.commit()

            return publication_insert.id
        except IntegrityError:
            return None


def insert_documents(documents: list[dict[str, str]], publication_id: int) -> list[int]:
    """
    Insert documents into the database
    """
    with Session(engine) as session:
        documents_insert = list(
            map(
                lambda document:
                Document(
                    id_publication=publication_id,
                    url=
                    ("https://rd-agri.fr" + document['url']) if document['url'].startswith("/")
                    else document['url'],
                    title=document['titre'],
                    created_at=dateutil.parser.parse(document['dateCreation']) if document[
                        'dateCreation'] else None,
                    file_type=determine_document_type(document["url"])
                ), documents
            )
        )
        session.add_all(documents_insert)
        session.commit()
        return list(map(lambda x: x.id, documents_insert))


def get_document(text_extracted: bool, number_of_documents: int = 1) -> list[type[Document]]:
    """
    Get documents from the database
    """
    with Session(engine) as session:
        documents: list[type[Document]] = session.query(Document).limit(
            number_of_documents
        ).all()
        return documents


def get_documents_count_by_origin():
    with Session(engine) as session:
        counts = session.query(
            func.split_part(func.split_part(Document.url, "://", 2), "/", 1), func.count()
        ).where(
            Document.file_type == 'pdf'
        ).group_by(
            func.split_part(func.split_part(Document.url, "://", 2), "/", 1)
        ).order_by(
            desc(func.count())
        ).all()

        return counts


def get_number_of_pdfs():
    with Session(engine) as session:
        count = session.query(
            func.count()
        ).where(
            Document.file_type == 'pdf'
        ).scalar()

        return count


def get_pdf_from_url(base_url: str):
    with Session(engine) as session:
        documents = session.query(Document.id).filter(
            Document.url.like(f"%{base_url}%")
        ).all()
        return documents


def mark_documents_for_ocr(ids: list[int]):
    with Session(engine) as session:
        session.query(Document).filter(
            Document.id.in_(ids)
        ).update(
            {Document.tournament_document: True}
        )
        session.commit()


def replace_document_from_ocr(id: int):
    with Session(engine) as session:
        new_document = session.query(Document.id).filter(
            Document.tournament_document.is_(False) & (Document.file_type == 'pdf')
        ).order_by(func.random()).first()

        session.query(Document).filter(
            Document.id == id
        ).update(
            {Document.tournament_document: False}
        )
        session.query(Document).filter(
            Document.id == new_document[0]
        ).update(
            {Document.tournament_document: True}
        )
        session.commit()


def get_document_for_tournament(number: int = 1, not_ids: list[int] = None):
    with Session(engine) as session:
        document = session.query(
            Document.id, Document.url, Document.title
        ).where(
            Document.tournament_document.is_(True) & Document.extraction_date.is_(None) & (
                Document.id.notin_(not_ids) if not_ids else True)
        ).limit(number).all()
        return document


def get_document_without_ocr(number: int = 1, not_ids: list[int] = None):
    with Session(engine) as session:
        document = session.query(
            Document.id, Document.url, Document.title
        ).where(
            Document.extraction_date.is_(None) & (Document.file_type == 'pdf') & (
                Document.id.notin_(not_ids) if not_ids else True)
        ).order_by(func.random()).limit(number).all()
        return document


def add_ocr_to_document(document_id: int, ocr_content: str):
    with Session(engine) as session:
        session.query(Document).filter(
            Document.id == document_id
        ).update(
            {Document.extraction_date: datetime.now(), Document.content: ocr_content}
        )
        session.commit()


def mark_document_unavailable(id: int):
    with Session(engine) as session:
        session.query(Document).filter(
            Document.id == id
        ).update(
            {Document.extraction_date: datetime.now(), Document.file_type: "unavailable"}
        )
        session.commit()
