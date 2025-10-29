from database.models import HistoriqueDuel

from datetime import datetime
from typing import Optional
from dotenv import load_dotenv
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def insert_duel_to_hist(id_doc_a: int, id_doc_b: int, alias: str, justification: Optional[str] = None,
                        id_winner: Optional[int] = None):
    session = SessionLocal()
    duel = HistoriqueDuel(
        document_1_id=id_doc_a,
        document_2_id=id_doc_b,
        winner_id=id_winner,
        comparison_criterion=alias,
        justification=justification,
        timestamp_duel=datetime.now()
    )
    session.add(duel)
    session.commit()
    session.close()


def check_duel_in_hist(id_doc_a: int, id_doc_b: int, alias: str) -> bool:
    session = SessionLocal()
    duels = session.query(HistoriqueDuel).filter(
        HistoriqueDuel.document_1_id == id_doc_a, HistoriqueDuel.document_2_id == id_doc_b,
        HistoriqueDuel.comparison_criterion == alias
    ).all()
    duels += session.query(HistoriqueDuel).filter(
        HistoriqueDuel.document_1_id == id_doc_b, HistoriqueDuel.document_2_id == id_doc_a,
        HistoriqueDuel.comparison_criterion == alias
    ).all()
    session.close()
    if duels:
        return True
    else:
        return False


def clear_hist():
    # delete all existing 
    pass


if __name__ == "__main__":
    print(check_duel_in_hist(111, 113, "impact_economique"))
