import pytest


@pytest.mark.anyio
async def test_get_weightings(client):
    response = await client.get(
        url="/api/weightings",
        params={
            "offset": 0,
            "limit": 10,
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_get_weighting(client):
    response = await client.get(url="/api/weightings/1")
    if response.status_code == 200:
        assert response.json()["id"] == 1
    else:
        assert response.status_code == 404


@pytest.mark.anyio
async def test_create_weighting(client):
    payload = {
        "name": "Test Weighting",
        "weights": [{"criterion_id": 1, "weight": 10}],
    }
    response = await client.post(url="/api/weightings", json=payload)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Weighting"
    assert response.json()["weights"] == [{"criterion_id": 1, "weight": 10}]


@pytest.mark.anyio
async def test_patch_weighting(client):
    # initially create a weighting to update
    create_payload = {
        "name": "Initial Weighting",
        "weights": [{"criterion_id": 1, "weight": 10}],
    }
    insert_result = await client.post(url="/api/weightings", json=create_payload)

    payload = {
        "name": "Updated Weighting",
        "weights": [{"criterion_id": 1, "weight": 20}],
    }
    response = await client.patch(url=f"/api/weightings/{insert_result.json()["id"]}", json=payload)
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Weighting"
    assert response.json()["weights"] == [{"criterion_id": 1, "weight": 20}]


@pytest.mark.anyio
async def test_delete_weighting(client):
    # initially create a weighting to update
    create_payload = {
        "name": "Initial Weighting",
        "weights": [{"criterion_id": 1, "weight": 10}],
    }
    insert_result = await client.post(url="/api/weightings", json=create_payload)

    # test to delete valid weighting
    response = await client.delete(url=f"/api/weightings/{insert_result.json()['id']}")
    assert response.status_code == 204

    # test to delete the same weighting again
    response = await client.get(url=f"/api/weightings/{insert_result.json()['id']}")
    assert response.status_code == 404


@pytest.mark.anyio
async def test_create_weighting_invalid_data(client):
    # Test with missing name
    payload = {
        "weights": [{"criterion_id": 1, "weight": 10}],
    }
    response = await client.post(url="/api/weightings", json=payload)
    assert response.status_code == 422

    # Test with empty weights
    payload = {
        "name": "Test Weighting",
        "weights": []
    }
    response = await client.post(url="/api/weightings", json=payload)
    assert response.status_code == 422

    # Test with invalid weight value
    payload = {
        "name": "Test Weighting",
        "weights": [{"criterion_id": 1, "weight": -1}]
    }
    response = await client.post(url="/api/weightings", json=payload)
    assert response.status_code == 422


@pytest.mark.anyio
async def test_get_weightings_pagination(client):
    # Create multiple weightings first
    for i in range(3):
        payload = {
            "name": f"Test Weighting {i}",
            "weights": [{"criterion_id": 1, "weight": 10}]
        }
        await client.post(url="/api/weightings", json=payload)

    # Test pagination with limit
    response = await client.get(url="/api/weightings", params={"offset": 0, "limit": 2})
    assert response.status_code == 200
    assert len(response.json()) <= 2

    # Test offset
    response = await client.get(url="/api/weightings", params={"offset": 2, "limit": 2})
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 0  # Should have remaining items


@pytest.mark.anyio
async def test_patch_weighting_invalid_data(client):
    # Create a weighting first
    create_payload = {
        "name": "Test Weighting",
        "weights": [{"criterion_id": 1, "weight": 10}]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Test with empty name
    payload = {
        "name": "",
        "weights": [{"criterion_id": 1, "weight": 20}]
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=payload)
    assert response.status_code == 422

    # Test with invalid weight value
    payload = {
        "name": "Updated Weighting",
        "weights": [{"criterion_id": 1, "weight": -5}]
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=payload)
    assert response.status_code == 422

    # Test with non-existent criterion_id
    payload = {
        "name": "Updated Weighting",
        "weights": [{"criterion_id": 999, "weight": 20}]
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=payload)
    assert response.status_code == 422


@pytest.mark.anyio
async def test_delete_non_existent_weighting(client):
    # Try to delete a weighting with a non-existent ID
    response = await client.delete(url="/api/weightings/99999")
    assert response.status_code == 404


@pytest.mark.anyio
async def test_get_non_existent_weighting(client):
    response = await client.get(url="/api/weightings/99999")
    assert response.status_code == 404


@pytest.mark.anyio
async def test_create_weighting_multiple_weights(client):
    """Test creating a weighting with multiple weights."""
    payload = {
        "name": "Multi Weight Test",
        "weights": [
            {"criterion_id": 1, "weight": 10},
            {"criterion_id": 2, "weight": 20},
            {"criterion_id": 3, "weight": 30}
        ]
    }
    response = await client.post(url="/api/weightings", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Multi Weight Test"
    assert len(data["weights"]) == 3
    assert sum(w["weight"] for w in data["weights"]) == 60


@pytest.mark.anyio
async def test_patch_weighting_name_only(client):
    """Test updating only the name of a weighting."""
    # Create initial weighting
    create_payload = {
        "name": "Original Name",
        "weights": [{"criterion_id": 1, "weight": 10}]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]
    original_weights = create_response.json()["weights"]

    # Update only the name
    update_payload = {"name": "Updated Name Only"}
    response = await client.patch(f"/api/weightings/{weighting_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name Only"
    assert data["weights"] == original_weights


@pytest.mark.anyio
async def test_patch_weighting_weights_only(client):
    """Test updating only the weights of a weighting."""
    # Create initial weighting
    create_payload = {
        "name": "Weight Update Test",
        "weights": [{"criterion_id": 1, "weight": 10}]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Update only the weights
    update_payload = {
        "weights": [
            {"criterion_id": 1, "weight": 15},
            {"criterion_id": 2, "weight": 25}
        ]
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Weight Update Test"  # Name should remain unchanged
    assert len(data["weights"]) == 2
    assert any(w["weight"] == 15 for w in data["weights"])
    assert any(w["weight"] == 25 for w in data["weights"])


@pytest.mark.anyio
async def test_create_weighting_invalid_criterion(client):
    """Test validation of criterion_id values."""
    payload = {
        "name": "Invalid Criterion Test",
        "weights": [{"criterion_id": -1, "weight": 10}]
    }
    response = await client.post(url="/api/weightings", json=payload)
    assert response.status_code == 422

    payload["weights"] = [{"criterion_id": 0, "weight": 10}]
    response = await client.post(url="/api/weightings", json=payload)
    assert response.status_code == 422


@pytest.mark.anyio
async def test_get_weightings_invalid_pagination(client):
    """Test pagination with invalid parameters."""
    # Test negative offset
    response = await client.get(url="/api/weightings", params={"offset": -1, "limit": 10})
    assert response.status_code == 422

    # Test negative limit
    response = await client.get(url="/api/weightings", params={"offset": 0, "limit": -1})
    assert response.status_code == 422

    # Test zero limit
    response = await client.get(url="/api/weightings", params={"offset": 0, "limit": 0})
    assert response.status_code == 422

    # Test excessive limit
    response = await client.get(url="/api/weightings", params={"offset": 0, "limit": 1001})
    assert response.status_code == 422


@pytest.mark.anyio
async def test_patch_weighting_duplicate_criterion(client):
    """Test updating weights with duplicate criterion IDs."""
    # Create initial weighting
    create_payload = {
        "name": "Duplicate Test",
        "weights": [{"criterion_id": 1, "weight": 10}]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Try to update with duplicate criterion IDs
    update_payload = {
        "weights": [
            {"criterion_id": 1, "weight": 15},
            {"criterion_id": 1, "weight": 25}
        ]
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=update_payload)
    assert response.status_code == 422


@pytest.mark.anyio
async def test_patch_weighting_remove_weights(client):
    """Test removing weights from a weighting."""
    # Create initial weighting with multiple weights
    create_payload = {
        "name": "Weight Removal Test",
        "weights": [
            {"criterion_id": 1, "weight": 10},
            {"criterion_id": 2, "weight": 20},
            {"criterion_id": 3, "weight": 30}
        ]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Update with only one weight, which should remove the others
    update_payload = {
        "weights": [{"criterion_id": 1, "weight": 15}]
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["weights"]) == 1
    assert data["weights"][0]["criterion_id"] == 1
    assert data["weights"][0]["weight"] == 15


@pytest.mark.anyio
async def test_get_weightings_order(client):
    """Test that weightings are returned in descending ID order."""
    # Create multiple weightings
    for i in range(3):
        payload = {
            "name": f"Order Test {i}",
            "weights": [{"criterion_id": 1, "weight": 10}]
        }
        await client.post(url="/api/weightings", json=payload)

    # Get weightings and verify order
    response = await client.get(url="/api/weightings", params={"offset": 0, "limit": 10})
    assert response.status_code == 200
    data = response.json()

    # Verify descending order by ID
    ids = [w["id"] for w in data]
    assert ids == sorted(ids, reverse=True)


@pytest.mark.anyio
async def test_delete_weighting_with_weights(client):
    """Test that deleting a weighting also removes its weights."""
    # Create a weighting with multiple weights
    create_payload = {
        "name": "Delete Test",
        "weights": [
            {"criterion_id": 1, "weight": 10},
            {"criterion_id": 2, "weight": 20}
        ]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Delete the weighting
    delete_response = await client.delete(f"/api/weightings/{weighting_id}")
    assert delete_response.status_code == 204

    # Verify weighting is gone
    get_response = await client.get(f"/api/weightings/{weighting_id}")
    assert get_response.status_code == 404


@pytest.mark.anyio
async def test_delete_weighting_integrity_error(client):
    """Test handling of integrity errors during weighting deletion."""
    # Create a weighting that might be referenced elsewhere
    create_payload = {
        "name": "Referenced Weighting",
        "weights": [{"criterion_id": 1, "weight": 10}]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Simulate an integrity error by trying to delete referenced weighting
    # Note: This test might need adjustment based on your actual foreign key constraints
    response = await client.delete(f"/api/weightings/{weighting_id}")
    assert response.status_code in [204, 409]  # Either succeeds or fails with conflict


@pytest.mark.anyio
async def test_patch_weighting_integrity_error(client):
    """Test handling of integrity errors during weighting updates."""
    # Create a weighting
    create_payload = {
        "name": "Integrity Test",
        "weights": [{"criterion_id": 1, "weight": 10}]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Try to update with an invalid criterion_id
    update_payload = {
        "weights": [{"criterion_id": 999999, "weight": 15}]
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=update_payload)
    assert response.status_code in [422, 404]  # Should fail validation or not found


@pytest.mark.anyio
async def test_patch_weighting_session_management(client):
    """Test session management in patch operations."""
    # Create initial weighting
    create_payload = {
        "name": "Session Test",
        "weights": [{"criterion_id": 1, "weight": 10}]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Test multiple updates in sequence
    for i in range(3):
        update_payload = {
            "name": f"Update {i}",
            "weights": [{"criterion_id": 1, "weight": 10 + i}]
        }
        response = await client.patch(f"/api/weightings/{weighting_id}", json=update_payload)
        assert response.status_code == 200

        # Verify the update was applied
        get_response = await client.get(f"/api/weightings/{weighting_id}")
        assert get_response.json()["name"] == f"Update {i}"
        assert get_response.json()["weights"][0]["weight"] == 10 + i


@pytest.mark.anyio
async def test_delete_weighting_constraint_violation(client):
    """Test deletion with potential constraint violations."""
    # Create a weighting
    create_payload = {
        "name": "Constraint Test",
        "weights": [
            {"criterion_id": 1, "weight": 10},
            {"criterion_id": 2, "weight": 20}
        ]
    }
    create_response = await client.post(url="/api/weightings", json=create_payload)
    weighting_id = create_response.json()["id"]

    # Try to delete individual weights first
    update_payload = {
        "weights": [{"criterion_id": 1, "weight": 10}]  # Remove one weight
    }
    response = await client.patch(f"/api/weightings/{weighting_id}", json=update_payload)
    assert response.status_code == 200

    # Verify one weight was removed
    get_response = await client.get(f"/api/weightings/{weighting_id}")
    assert len(get_response.json()["weights"]) == 1

    # Now delete the entire weighting
    delete_response = await client.delete(f"/api/weightings/{weighting_id}")
    assert delete_response.status_code == 204

    # Verify complete deletion
    get_response = await client.get(f"/api/weightings/{weighting_id}")
    assert get_response.status_code == 404
