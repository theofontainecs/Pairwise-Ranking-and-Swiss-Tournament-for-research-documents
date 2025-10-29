import pytest
from sqlalchemy.engine.create import create_engine
from sqlalchemy.ext.asyncio.engine import create_async_engine
from sqlalchemy.ext.asyncio.session import AsyncSession, async_sessionmaker

from httpx import ASGITransport, AsyncClient
from database.models import Base
from database import get_database
from app.main import create_app
from settings.settings import get_settings
from sqlalchemy_utils import database_exists, create_database


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session")
async def async_engine(anyio_backend):
    db_url = get_settings().database_url.replace("+asyncpg", "")
    db_url_async = get_settings().database_url.replace(
        "postgresql://", "postgresql+asyncpg://"
    )

    if not database_exists(db_url):
        create_database(db_url)
        Base.metadata.create_all(bind=create_engine(url=db_url))

    async_engine = create_async_engine(
        url=db_url_async,
        pool_size=20,  # Increase pool size for concurrent operations
        max_overflow=10,
        echo=False,
        isolation_level="AUTOCOMMIT",  # Use autocommit by default
    )

    yield async_engine
    await async_engine.dispose()


@pytest.fixture(scope="function")
async def async_session_maker(async_engine):
    """Create a new database session for a test."""
    AsyncSessionMaker = async_sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    yield AsyncSessionMaker()


@pytest.fixture(scope="function")
def app_with_test_db(async_engine, async_session_maker):
    async def get_test_db():
        async with async_session_maker as session:
            try:
                yield session
            finally:
                await session.rollback()

    app = create_app()
    app.dependency_overrides[get_database] = get_test_db

    yield app


@pytest.fixture(scope="function")
async def client(app_with_test_db):
    transport = ASGITransport(app=app_with_test_db)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
