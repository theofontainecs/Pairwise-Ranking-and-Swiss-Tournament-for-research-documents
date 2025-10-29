from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import Criterion


async def test_get_criteria(client: AsyncClient, async_session_maker: AsyncSession):
    """Test getting all criteria."""
    # Query for test criteria to use in the assertion
    async with async_session_maker as session:
        result = await session.execute(
            select(Criterion).where(Criterion.alias.in_(['innovation_test', 'feasibility_test', 'impact_test']))
        )
        test_criteria = result.scalars().all()

    response = await client.get("/api/criteria")
    assert response.status_code == 200

    criteria = response.json()
    assert len(criteria) >= 3  # At least the ones we created

    # Check that our test criteria are included in the response
    test_aliases = {c.alias for c in test_criteria}
    response_aliases = {c["alias"] for c in criteria}
    assert test_aliases.issubset(response_aliases)


async def test_create_criterion(client: AsyncClient):
    """Test creating a new criterion."""
    new_criterion = {
        "alias": "new_criterion",
        "name": "New Criterion",
        "prompt_system": "This is a system prompt for testing.",
        "prompt_user": "This is a user prompt for testing.",
    }

    response = await client.post("/api/criteria", json=new_criterion)
    print(response.json())
    assert response.status_code == 201

    created = response.json()
    assert created["alias"] == new_criterion["alias"]
    assert created["name"] == new_criterion["name"]
    assert created["prompt_system"] == new_criterion["prompt_system"]
    assert created["prompt_user"] == new_criterion["prompt_user"]


async def test_get_criterion(client: AsyncClient, async_session_maker: AsyncSession):
    """Test getting a specific criterion by ID."""
    # Get an existing criterion ID from the database
    async with async_session_maker as session:
        result = await session.execute(
            select(Criterion).where(Criterion.alias == 'innovation_test')
        )
        criterion = result.scalar_one()
        criterion_id = criterion.id

    response = await client.get(f"/api/criteria/{criterion_id}")
    assert response.status_code == 200

    response_criterion = response.json()
    assert response_criterion["id"] == criterion_id
    assert response_criterion["alias"] == criterion.alias
    assert response_criterion["name"] == criterion.name


async def test_get_nonexistent_criterion(client: AsyncClient):
    """Test getting a criterion that doesn't exist."""
    response = await client.get("/api/criteria/99999")  # Assuming this ID doesn't exist
    assert response.status_code == 404


async def test_update_criterion(client: AsyncClient, async_session_maker: AsyncSession):
    """Test updating a criterion."""
    # Get an existing criterion ID from the database
    async with async_session_maker as session:
        result = await session.execute(
            select(Criterion).where(Criterion.alias == 'innovation_test')
        )
        criterion = result.scalar_one()
        criterion_id = criterion.id

    update_data = {
        "name": "Updated Name",
        "prompt_system": "Updated system prompt",
    }

    response = await client.put(f"/api/criteria/{criterion_id}", json=update_data)
    assert response.status_code == 200

    updated = response.json()
    assert updated["id"] == criterion_id
    assert updated["name"] == update_data["name"]
    assert updated["prompt_system"] == update_data["prompt_system"]
    # Alias should remain unchanged
    assert updated["alias"] == criterion.alias


async def test_update_nonexistent_criterion(client: AsyncClient):
    """Test updating a criterion that doesn't exist."""
    update_data = {
        "name": "This will fail",
    }

    response = await client.put("/api/criteria/99999", json=update_data)
    assert response.status_code == 404


async def test_delete_criterion(client: AsyncClient, async_session_maker: AsyncSession):
    """Test deleting a criterion."""
    # Get the ID of the criterion that's marked for deletion
    result = await async_session_maker.execute(
        select(Criterion).where(Criterion.alias == 'to_be_deleted')
    )
    criterion = result.scalar_one()
    criterion_id = criterion.id

    response = await client.delete(f"/api/criteria/{criterion_id}")
    assert response.status_code == 204

    # Verify it's gone
    response = await client.get(f"/api/criteria/{criterion_id}")
    assert response.status_code == 404


async def test_delete_nonexistent_criterion(client: AsyncClient):
    """Test deleting a criterion that doesn't exist."""
    response = await client.delete("/api/criteria/99999")
    assert response.status_code == 404
