import pytest
from database.models import Criterion
from sqlalchemy import select


@pytest.mark.anyio
async def test_get_documents(client):
    response = await client.get(
        url="/api/documents",
        params={
            "query": "example",
            "limit": 10,
            "offset": 0,
            "weighting_id": 1,
            "start_year": 2020,
            "end_year": 2023,
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)


@pytest.mark.anyio
async def test_get_document(client):
    response = await client.get(url="/api/document/1")
    if response.status_code == 200:
        assert response.json()["metadata"]["id"] == 1
    else:
        assert response.status_code == 404


@pytest.mark.anyio
async def test_get_documents_disabled_criterias(client, async_session_maker):
    async with async_session_maker as session:
        result = await session.execute(
            select(Criterion.id).where(Criterion.alias == "criterion1")
        )
        criterion_id = result.scalar()

    response = await client.get(
        url="/api/documents",
        params={
            "weighting_id": 1,
            "disabled_criteria": criterion_id,
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)
    for document in response.json()["data"]:
        for score in document["scores"]:
            assert score["criterion"]["alias"] != "criterion1", "Disabled criterion should not be present in scores"
