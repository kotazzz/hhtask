import pytest

from app.models import User


@pytest.mark.asyncio
async def test_register_endpoint_returns_tokens(client):
    payload = {"username": "dave", "email": "dave@example.com", "password": "pass1234"}
    response = await client.post("/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str)
    assert isinstance(data["refresh_token"], str)

    user = await User.get(username="dave")
    assert user.email == "dave@example.com"

    duplicate = await client.post("/auth/register", json=payload)
    assert duplicate.status_code == 400
    assert duplicate.json()["detail"] == "username_taken"


@pytest.mark.asyncio
async def test_login_endpoint_requires_valid_credentials(client):
    register_payload = {"username": "erin", "email": "erin@example.com", "password": "pass1234"}
    register_response = await client.post("/auth/register", json=register_payload)
    assert register_response.status_code == 201

    login_payload = {"username": "erin", "password": "pass1234"}
    login_response = await client.post("/auth/login", json=login_payload)
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert tokens["token_type"] == "bearer"
    assert "access_token" in tokens
    assert "refresh_token" in tokens

    bad_login = await client.post(
        "/auth/login",
        json={"username": "erin", "password": "wrongpass"},
    )
    assert bad_login.status_code == 401
    assert bad_login.json()["detail"] == "invalid_credentials"

    bad_cred = await client.post(
        "/auth/login",
        json={"username": "erin", "password": "wrong"},
    )
    assert bad_cred.status_code == 422


@pytest.mark.asyncio
async def test_profile_endpoints_and_password_change_and_refresh(client):
    register_payload = {"username": "zoe", "email": "zoe@example.com", "password": "pass1234"}
    reg = await client.post("/auth/register", json=register_payload)
    assert reg.status_code == 201
    login_payload = {"username": "zoe", "password": "pass1234"}
    login = await client.post("/auth/login", json=login_payload)
    tokens = login.json()
    access = tokens["access_token"]
    refresh = tokens["refresh_token"]
    profile_resp = await client.get("/auth/profile", headers={"Authorization": f"Bearer {access}"})
    assert profile_resp.status_code == 200
    data = profile_resp.json()
    assert data["username"] == "zoe"
    update_resp = await client.put(
        "/auth/profile",
        json={"username": "zoe2"},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["username"] == "zoe2"
    # change password
    change = await client.post(
        "/auth/change-password",
        json={"current_password": "pass1234", "new_password": "newpass123"},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert change.status_code == 200
    new_tokens = change.json()
    new_access = new_tokens["access_token"]
    # old refresh should now be invalid due to token_version bump
    old_refresh_attempt = await client.post("/auth/refresh", json={"refresh_token": refresh})
    assert old_refresh_attempt.status_code == 401
    # refresh with new refresh token
    valid_refresh = await client.post("/auth/refresh", json={"refresh_token": new_tokens["refresh_token"]})
    assert valid_refresh.status_code == 200
    # soft delete
    delete_resp = await client.delete("/auth/profile", headers={"Authorization": f"Bearer {new_access}"})
    assert delete_resp.status_code == 204
    deleted_profile = await client.get("/auth/profile", headers={"Authorization": f"Bearer {new_access}"})
    assert deleted_profile.status_code == 401
    deleted_refresh_attempt = await client.post("/auth/refresh", json={"refresh_token": new_tokens["refresh_token"]})
    assert deleted_refresh_attempt.status_code == 401


@pytest.mark.asyncio
async def test_profile_update_email_and_error_cases(client):
    # Create user
    reg = await client.post("/auth/register", json={"username": "jane", "email": "jane@example.com", "password": "pass1234"})
    assert reg.status_code == 201
    tokens = reg.json()
    access = tokens["access_token"]
    
    # Update email
    update = await client.put("/auth/profile", json={"email": "newemail@example.com"}, headers={"Authorization": f"Bearer {access}"})
    assert update.status_code == 200
    assert update.json()["email"] == "newemail@example.com"
    
    # Try to take existing username
    await client.post("/auth/register", json={"username": "other", "email": "other@example.com", "password": "pass1234"})
    username_conflict = await client.put("/auth/profile", json={"username": "other"}, headers={"Authorization": f"Bearer {access}"})
    assert username_conflict.status_code == 400
    assert username_conflict.json()["detail"] == "username_taken"
    
    # Try to take existing email
    email_conflict = await client.put("/auth/profile", json={"email": "other@example.com"}, headers={"Authorization": f"Bearer {access}"})
    assert email_conflict.status_code == 400
    assert email_conflict.json()["detail"] == "email_taken"


@pytest.mark.asyncio
async def test_change_password_error_cases(client):
    # Create user
    reg = await client.post("/auth/register", json={"username": "tom", "email": "tom@example.com", "password": "pass1234"})
    tokens = reg.json()
    access = tokens["access_token"]
    
    # Wrong current password
    bad_pw = await client.post(
        "/auth/change-password",
        json={"current_password": "wrongpass", "new_password": "newpass123"},
        headers={"Authorization": f"Bearer {access}"}
    )
    assert bad_pw.status_code == 400
    assert bad_pw.json()["detail"] == "invalid_password"


@pytest.mark.asyncio
async def test_check_permission_with_service(client, super_admin_headers):
    """Test permission checking through service layer"""
    from app.models import Resource, Role, Permission, PermissionActions, User
    from app.security import get_password_hash
    from app import service
    
    # Create a resource
    res = await client.post("/resources", json={"name": "testres", "description": "Test"}, headers=super_admin_headers)
    assert res.status_code == 201
    resource_id = res.json()["id"]
    
    # Create a role and user with limited permissions
    role = await Role.create(name="viewer_svc")
    resource = await Resource.get(id=resource_id)
    perm = await Permission.create(role=role, resource=resource, actions=PermissionActions.READ.value)
    
    user = await User.create(username="viewersvc", email="viewersvc@example.com", hashed_password=get_password_hash("pass1234"), role=role)
    
    # Test check_permission via service
    has_read = await service.check_permission(user, resource_id, PermissionActions.READ)
    assert has_read
    
    has_write = await service.check_permission(user, resource_id, PermissionActions.WRITE)
    assert not has_write
    
    has_delete = await service.check_permission(user, resource_id, PermissionActions.DELETE)
    assert not has_delete


@pytest.mark.asyncio
async def test_mock_item_functions(client, super_admin_headers):
    """Test mock data generation functions"""
    from app import service
    
    # Test generate_mock_items
    total, items = service.generate_mock_items(1, 10, 0)
    assert total == 100
    assert len(items) == 10
    
    # Test get_mock_item
    item = service.get_mock_item(1, 50)
    assert item is not None
    assert item["id"] == 50
    
    # Test out of range
    assert service.get_mock_item(1, 0) is None
    assert service.get_mock_item(1, 101) is None



