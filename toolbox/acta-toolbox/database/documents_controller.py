from sqlalchemy import create_engine

from database.models import Document
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from typing import Optional
from datetime import date, datetime
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def insert_document(id_publication: int, url: str, file_type: str,
                    title: Optional[str] = None, created_at: Optional[date] = None,
                    extraction_date: Optional[datetime] = None, tournament_document: bool = False,
                    content: Optional[str] = None,
                    ) -> Document:
    session = SessionLocal()

    document = Document(
        id_publication=id_publication,
        url=url,
        title=title,
        created_at=created_at,
        file_type=file_type,
        extraction_date=extraction_date,
        tournament_document=tournament_document,
        content=content
    )

    session.add(document)
    session.commit()
    session.refresh(document)
    session.close()
    return document


def get_content(id_doc):
    session = SessionLocal()
    document = session.query(Document).filter(Document.id == id_doc).first()
    session.close()
    return document.content
