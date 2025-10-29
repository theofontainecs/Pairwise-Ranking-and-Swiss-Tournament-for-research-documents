from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import TestCriterion, Criterion


async def test_get_test_criteria(client: AsyncClient, async_session_maker: AsyncSession):
    """Test getting all test criteria."""
    async with async_session_maker as session:
        result = await session.execute(
            select(TestCriterion).where(
                TestCriterion.name.in_(['Test Criterion 1', 'Test Criterion 2', 'Test Innovation'])
            )
        )
        test_criteria = result.scalars().all()

    response = await client.get("/api/test/criteria")
    assert response.status_code == 200

    criteria = response.json()
    assert len(criteria) >= 3

    test_ids = {c.id for c in test_criteria}
    response_ids = {c["id"] for c in criteria}
    assert test_ids.issubset(response_ids)


async def test_create_test_criterion(client: AsyncClient, async_session_maker: AsyncSession):
    """Test creating a new test criterion."""

    # find a criterion ID to use for the new test criterion
    async with async_session_maker as session:
        result = await session.execute(
            select(Criterion.id).where(Criterion.alias == 'feasibility_test')
        )
        criterion_id = result.scalar_one()

    new_test_criterion = {
        "criterion_id": criterion_id,
        "name": "New Test Criterion",
        "prompt_system": "This is a test system prompt for testing.",
        "prompt_user": "This is a test user prompt for testing.",
    }

    response = await client.post("/api/test/criteria", json=new_test_criterion)
    assert response.status_code == 201

    created = response.json()
    assert created["criterion_id"] == new_test_criterion["criterion_id"]
    assert created["name"] == new_test_criterion["name"]
    assert created["prompt_system"] == new_test_criterion["prompt_system"]
    assert created["prompt_user"] == new_test_criterion["prompt_user"]


async def test_get_test_criterion(client: AsyncClient, async_session_maker: AsyncSession):
    """Test getting a specific test criterion by ID."""

    async with async_session_maker as session:
        result = await session.execute(
            select(TestCriterion).where(TestCriterion.name == 'Test Criterion 1')
        )
        test_criterion = result.scalar_one()
        test_criterion_id = test_criterion.id

    response = await client.get(f"/api/test/criteria/{test_criterion_id}")
    assert response.status_code == 200

    response_criterion = response.json()
    assert response_criterion["id"] == test_criterion_id
    assert response_criterion["name"] == test_criterion.name
    assert response_criterion["prompt_system"] == test_criterion.prompt_system
    assert response_criterion["prompt_user"] == test_criterion.prompt_user


async def test_get_nonexistent_test_criterion(client: AsyncClient):
    """Test getting a test criterion that doesn't exist."""

    response = await client.get("/api/test/criteria/99999")  # Assuming this ID doesn't exist
    assert response.status_code == 404


async def test_update_test_criterion(client: AsyncClient, async_session_maker: AsyncSession):
    """Test updating a test criterion."""
    # Get an existing test criterion ID from the database
    async with async_session_maker as session:
        result = await session.execute(
            select(TestCriterion).where(TestCriterion.name == 'Test Criterion 2')
        )
        test_criterion = result.scalar_one()
        test_criterion_id = test_criterion.id

    update_data = {
        "name": "Updated Test Name",
        "prompt_system": "Updated test system prompt",
    }

    response = await client.put(f"/api/test/criteria/{test_criterion_id}", json=update_data)
    assert response.status_code == 200

    updated = response.json()
    assert updated["id"] == test_criterion_id
    assert updated["name"] == update_data["name"]
    assert updated["prompt_system"] == update_data["prompt_system"]
    # Other fields should remain unchanged
    assert updated["criterion_id"] == test_criterion.criterion_id
    assert updated["prompt_user"] == test_criterion.prompt_user


async def test_update_nonexistent_test_criterion(client: AsyncClient):
    """Test updating a test criterion that doesn't exist."""
    update_data = {
        "name": "This will fail",
    }

    response = await client.put("/api/test/criteria/99999", json=update_data)
    assert response.status_code == 404


async def test_delete_test_criterion(client: AsyncClient, async_session_maker: AsyncSession):
    """Test deleting a test criterion."""
    # Get the ID of the test criterion that's marked for deletion
    async with async_session_maker as session:
        result = await session.execute(
            select(TestCriterion).where(TestCriterion.name == 'Test To Be Deleted')
        )
        test_criterion = result.scalar_one()
        test_criterion_id = test_criterion.id

    response = await client.delete(f"/api/test/criteria/{test_criterion_id}")
    assert response.status_code == 204

    # Verify it's gone
    response = await client.get(f"/api/test/criteria/{test_criterion_id}")
    assert response.status_code == 404


async def test_delete_nonexistent_test_criterion(client: AsyncClient):
    """Test deleting a test criterion that doesn't exist."""
    response = await client.delete("/api/test/criteria/99999")
    assert response.status_code == 404


async def test_create_test_criterion_with_invalid_criterion_id(client: AsyncClient):
    """Test creating a test criterion with an invalid base criterion ID."""
    new_test_criterion = {
        "criterion_id": 99999,  # Invalid criterion ID
        "alias": "invalid_criterion_test",
        "name": "Invalid Criterion Test",
        "prompt_system": "This should fail due to invalid criterion ID.",
        "prompt_user": "This should fail due to invalid criterion ID.",
    }

    response = await client.post("/api/test/criteria", json=new_test_criterion)
    assert response.status_code == 404  # Should return not found for missing base criterion
    assert "not found" in response.json()["detail"].lower()
