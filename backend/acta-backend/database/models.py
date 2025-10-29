from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    Text,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql.functions import func
from sqlalchemy.sql.schema import UniqueConstraint, PrimaryKeyConstraint

Base = declarative_base()


### Library ###

class Publication(Base):
    __tablename__ = "publications"
    __table_args__ = {"schema": "library"}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    original_id = Column(Text, nullable=False, unique=True)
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
    id_publication = Column(
        BigInteger, ForeignKey("library.publications.id"), nullable=False
    )
    url = Column(Text, nullable=False)
    title = Column(Text, nullable=True)
    created_at = Column(Date, nullable=True)
    file_type = Column(Text, nullable=False)
    extraction_date = Column(DateTime, nullable=True)
    tournament_document = Column(Boolean, nullable=False, default=False)
    content = Column(Text, nullable=True)

    publication = relationship("Publication", back_populates="documents")
    scores = relationship("ScoreDocument", back_populates="document")


class Tags(Base):
    __tablename__ = "tags"
    __table_args__ = (
        UniqueConstraint("type", "name"),
        {"schema": "library"}
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    type = Column(Text, nullable=False)
    name = Column(Text, nullable=False)


class PublicationsTags(Base):
    __tablename__ = "publications_tags"
    __table_args__ = (
        PrimaryKeyConstraint("publication_id", "tag_id"),
        {"schema": "library"}
    )

    publication_id = Column(BigInteger, ForeignKey("library.publications.id"), nullable=False)
    tag_id = Column(BigInteger, ForeignKey("library.tags.id"), nullable=False)


### Ranking ###

class HistoriqueDuel(Base):
    __tablename__ = "historique_duels"
    __table_args__ = (
        UniqueConstraint("document_1_id", "document_2_id", "criterion_id"),
        {"schema": "ranking"}
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    document_1_id = Column(
        BigInteger, ForeignKey("library.documents.id"), nullable=False
    )
    document_2_id = Column(
        BigInteger, ForeignKey("library.documents.id"), nullable=False
    )
    winner_id = Column(BigInteger, ForeignKey("library.documents.id"), nullable=True)
    criterion_id = Column(Integer, ForeignKey("ranking.criterion.id"), nullable=False)
    timestamp_duel = Column(DateTime, nullable=False)
    done = Column(Boolean, nullable=False, default=False)
    has_failed = Column(Boolean, nullable=False, default=False)
    task_id = Column(Integer, ForeignKey("task.tournament_task.id"), nullable=True)

    document_1 = relationship("Document", foreign_keys="HistoriqueDuel.document_1_id")
    document_2 = relationship("Document", foreign_keys="HistoriqueDuel.document_2_id")
    winner = relationship("Document", foreign_keys="HistoriqueDuel.winner_id")
    criterion = relationship("Criterion", back_populates="duels")


class ScoreDocument(Base):
    __tablename__ = "score_documents"
    __table_args__ = {"schema": "ranking"}
    # elo : ELO initialized to 1500

    document_id = Column(
        BigInteger, ForeignKey("library.documents.id"), primary_key=True, nullable=False
    )
    criterion_id = Column(Integer, ForeignKey("ranking.criterion.id"), primary_key=True, nullable=False)
    elo = Column(Float, nullable=True, default=1500)
    score = Column(Float, nullable=True)

    document = relationship("Document", back_populates="scores")
    criterion = relationship("Criterion", back_populates="scores")


class Criterion(Base):
    __tablename__ = "criterion"
    __table_args__ = {"schema": "ranking"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    alias = Column(Text, nullable=False, unique=True)
    name = Column(Text, nullable=False)
    prompt_system = Column(Text, nullable=False)
    prompt_user = Column(Text, nullable=False)

    weights = relationship("WeightCriterion", back_populates="criterion")
    duels = relationship("HistoriqueDuel", back_populates="criterion")
    scores = relationship("ScoreDocument", back_populates="criterion")
    tests = relationship("TestCriterion", back_populates="criterion")


class Weighting(Base):
    __tablename__ = "weighting"
    __table_args__ = {"schema": "ranking"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)  # ex: 'com", "charge_re"

    weights = relationship("WeightCriterion", back_populates="weighting")


class WeightCriterion(Base):
    __tablename__ = "weighting_criterion"
    __table_args__ = ({"schema": "ranking"})

    criterion_id = Column(Integer, ForeignKey("ranking.criterion.id"), primary_key=True)
    weighting_id = Column(Integer, ForeignKey("ranking.weighting.id"), primary_key=True)
    weight = Column(Integer, nullable=False)

    criterion = relationship("Criterion", back_populates="weights")
    weighting = relationship("Weighting", back_populates="weights")


### Ab Test ###

class SelectedDocsTest(Base):
    __tablename__ = "selected_docs_test"
    __table_args__ = {"schema": "ab_test"}

    test_id = Column(Integer, ForeignKey("ab_test.test_criterion.id"), primary_key=True)
    document_id = Column(BigInteger, ForeignKey("library.documents.id"), primary_key=True)

    test_criterion = relationship("TestCriterion", back_populates="documents")
    document = relationship("Document")


class TestCriterion(Base):
    __tablename__ = "test_criterion"
    __table_args__ = {"schema": "ab_test"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    criterion_id = Column(Integer, ForeignKey("ranking.criterion.id"), nullable=False)
    name = Column(Text, nullable=False)
    prompt_system = Column(Text, nullable=False)
    prompt_user = Column(Text, nullable=False)
    creation_date = Column(DateTime, nullable=False, server_default=func.now())

    criterion = relationship("Criterion", back_populates="tests")
    documents = relationship("SelectedDocsTest", back_populates="test_criterion")
    duels = relationship("HistoriqueDuelTest", back_populates="test_criterion")
    scores = relationship("ScoreDocumentTest", back_populates="test_criterion")


class HistoriqueDuelTest(Base):
    __tablename__ = "historique_duels_test"
    __table_args__ = (
        UniqueConstraint("document_1_id", "document_2_id", "test_id"),
        {"schema": "ab_test"}
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_1_id = Column(
        BigInteger, ForeignKey("library.documents.id"), nullable=False
    )
    document_2_id = Column(
        BigInteger, ForeignKey("library.documents.id"), nullable=False
    )
    winner_id = Column(BigInteger, ForeignKey("library.documents.id"), nullable=True)
    test_id = Column(Integer, ForeignKey("ab_test.test_criterion.id"), nullable=False)
    timestamp_duel = Column(DateTime, nullable=False)
    done = Column(Boolean, nullable=False, default=False)
    has_failed = Column(Boolean, nullable=False, default=False)
    task_id = Column(Integer, ForeignKey("task.test_task.id"), nullable=True)

    document_1 = relationship("Document", foreign_keys="HistoriqueDuelTest.document_1_id")
    document_2 = relationship("Document", foreign_keys="HistoriqueDuelTest.document_2_id")
    winner = relationship("Document", foreign_keys="HistoriqueDuelTest.winner_id")

    test_criterion = relationship("TestCriterion", back_populates="duels")


class ScoreDocumentTest(Base):
    __tablename__ = "score_document_test"
    __table_args__ = {"schema": "ab_test"}

    test_id = Column(Integer, ForeignKey("ab_test.test_criterion.id"), primary_key=True)
    document_id = Column(BigInteger, ForeignKey("library.documents.id"), primary_key=True)
    elo = Column(Float, nullable=True, default=1500)
    score = Column(Float, nullable=True)

    document = relationship("Document")
    test_criterion = relationship("TestCriterion", back_populates="scores")

### Task ###

class TournamentTask(Base):
    __tablename__ = "tournament_task"
    __table_args__ = {"schema": "task"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    creation_date = Column(DateTime, nullable=False, server_default=func.now())
    done = Column(Boolean, nullable=False, default=False)
    criterion_id = Column(Integer, ForeignKey("ranking.criterion.id"), nullable=False)

    criterion = relationship("Criterion")


class InsertionTask(Base):
    __tablename__ = "insertion_task"
    __table_args__ = {"schema": "task"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    creation_date = Column(DateTime, nullable=False, server_default=func.now())
    started = Column(Boolean, nullable=False, default=False)
    done = Column(Boolean, nullable=False, default=False)
    document_id = Column(BigInteger, ForeignKey("library.documents.id"), nullable=False)

    document = relationship("Document")


class TestTask(Base):
    __tablename__ = "test_task"
    __table_args__ = {"schema": "task"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    creation_date = Column(DateTime, nullable=False, server_default=func.now())
    done = Column(Boolean, nullable=False, default=False)
    test_id = Column(Integer, ForeignKey("ab_test.test_criterion.id"), nullable=False)

    test_criterion = relationship("TestCriterion")