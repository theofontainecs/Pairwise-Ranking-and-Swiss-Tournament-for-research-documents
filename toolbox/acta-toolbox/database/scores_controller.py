from database.models import ScoreDocument, Document
from utils.aliases import get_aliases

from sqlalchemy import select
from dotenv import load_dotenv
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def initialize_elos(id_doc, initial_elo=1500):
    # initialisation du score ELO pour un document
    session = SessionLocal()
    aliases = get_aliases()
    scores_document = session.query(ScoreDocument).filter_by(id_document=id_doc).first()
    if scores_document is None:
        scores_document = ScoreDocument(id_document=id_doc)
        for alias in aliases:
            setattr(scores_document, f"{alias}_elo", initial_elo)
        session.add(scores_document)
        session.commit()
    session.close()


def initialize_elos_for_all_documents():
    # on initialise les scores ELO pour tous les documents
    session = SessionLocal()
    all_documents = session.query(Document).all()
    for doc in all_documents:
        initialize_elos(doc.id)
    session.close()


def get_ordered_id_documents(alias, swiss_tournament=False):
    # document id sorted with descending ELO on the given alias
    session = SessionLocal()
    elo_field = getattr(ScoreDocument, f"{alias}_elo")
    if swiss_tournament:
        stmt = (
            select(ScoreDocument.id_document)
            .join(ScoreDocument.document)
            .order_by(elo_field.desc())
            .where(Document.tournament_document == True)
        )
    else:
        stmt = (
            select(ScoreDocument.id_document)
            .order_by(elo_field.desc())
        )
    id_documents = session.execute(stmt).scalars().all()
    session.close()

    return id_documents


def get_elo(id_doc, alias):
    session = SessionLocal()
    doc = session.query(ScoreDocument).filter_by(id_document=id_doc).first()
    session.close()
    return getattr(doc, f"{alias}_elo")


def set_elo(id_doc, alias, elo):
    session = SessionLocal()
    doc = session.query(ScoreDocument).filter_by(id_document=id_doc).first()
    setattr(doc, f"{alias}_elo", elo)
    session.add(doc)
    session.commit()
    session.refresh(doc)
    session.close()


def update_score(alias):
    session = SessionLocal()
    request = (
        "UPDATE ranking.score_documents "
        f"SET {alias}_score = CASE "
        f"WHEN sub.min_elo = sub.max_elo THEN 10.0 "
        f"ELSE (({alias}_elo - sub.min_elo) / (sub.max_elo - sub.min_elo ))* 20.0 "
        f"END "
        f"FROM (SELECT MIN({alias}_elo) as min_elo, MAX({alias}_elo) as max_elo FROM ranking.score_documents) as sub"
    )
    session.execute(text(request))
    session.commit()
    session.close()


def update_all_scores():
    aliases = get_aliases()
    for alias in aliases:
        update_score(alias)
