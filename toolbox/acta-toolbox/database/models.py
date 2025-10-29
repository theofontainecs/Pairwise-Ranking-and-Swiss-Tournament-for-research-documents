from sqlalchemy import Column, Integer, BigInteger, Text, Boolean, Date, DateTime, Float, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Publication(Base):
    __tablename__ = "publications"
    __table_args__ = {"schema": "library"}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    id_original = Column(Text, nullable=False, unique=True)
    title = Column(Text, nullable=True)
    year = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    organisms = Column(ARRAY(Text), nullable=True)
    publisher = Column(Text, nullable=True)
    authors = Column(ARRAY(Text), nullable=True)

    documents = relationship("Document", back_populates="publication")


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = {"schema": "library"}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    id_publication = Column(BigInteger, ForeignKey("library.publications.id"), nullable=False)
    url = Column(Text, nullable=False)
    title = Column(Text, nullable=True)
    created_at = Column(Date, nullable=True)
    file_type = Column(Text, nullable=False)
    extraction_date = Column(DateTime, nullable=True)
    tournament_document = Column(Boolean, nullable=False, default=False)
    content = Column(Text, nullable=True)

    publication = relationship("Publication", back_populates="documents")
    scores = relationship("ScoreDocument", back_populates="document")


class HistoriqueDuel(Base):
    __tablename__ = "historique_duels"
    __table_args__ = {"schema": "ranking"}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    document_1_id = Column(BigInteger, ForeignKey("library.documents.id"), nullable=False)
    document_2_id = Column(BigInteger, ForeignKey("library.documents.id"), nullable=False)
    winner_id = Column(BigInteger, ForeignKey("library.documents.id"), nullable=True)
    comparison_criterion = Column(Text, nullable=False)
    justification = Column(Text, nullable=True)
    timestamp_duel = Column(DateTime, nullable=False)
    has_failed = Column(Boolean, nullable=False, default=False)

    document_1 = relationship("Document", foreign_keys="HistoriqueDuel.document_1_id")
    document_2 = relationship("Document", foreign_keys="HistoriqueDuel.document_2_id")
    winner = relationship("Document", foreign_keys="HistoriqueDuel.winner_id")


class ScoreDocument(Base):
    __tablename__ = "score_documents"
    __table_args__ = {"schema": "ranking"}
    # elo : ELO initialized to 1500
    # score : grade between 0 and 20

    id_document = Column(BigInteger, ForeignKey("library.documents.id"), primary_key=True, nullable=False)

    global_score = Column(Float, nullable=True)

    etape_marquante_ita_elo = Column(Float, nullable=True)
    etape_marquante_ita_score = Column(Float, nullable=True)

    ancien_pertinent_actuel_elo = Column(Float, nullable=True)
    ancien_pertinent_actuel_score = Column(Float, nullable=True)

    impact_economique_elo = Column(Float, nullable=True)
    impact_economique_score = Column(Float, nullable=True)

    impact_environnemental_elo = Column(Float, nullable=True)
    impact_environnemental_score = Column(Float, nullable=True)

    impact_social_elo = Column(Float, nullable=True)
    impact_social_score = Column(Float, nullable=True)

    effet_large_acteurs_elo = Column(Float, nullable=True)
    effet_large_acteurs_score = Column(Float, nullable=True)

    reponse_enjeux_acta_elo = Column(Float, nullable=True)
    reponse_enjeux_acta_score = Column(Float, nullable=True)

    accessible_non_experts_elo = Column(Float, nullable=True)
    accessible_non_experts_score = Column(Float, nullable=True)

    mise_en_oeuvre_locale_elo = Column(Float, nullable=True)
    mise_en_oeuvre_locale_score = Column(Float, nullable=True)

    exemplarite_valeur_technique_elo = Column(Float, nullable=True)
    exemplarite_valeur_technique_score = Column(Float, nullable=True)

    document = relationship("Document", back_populates="scores")
