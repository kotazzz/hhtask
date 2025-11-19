import pytest


@pytest.mark.asyncio
async def test_resource_crud_endpoints(client, super_admin_headers):
	create_payload = {"name": "reports", "description": "Monthly"}
	created = await client.post("/resources", json=create_payload, headers=super_admin_headers)
	assert created.status_code == 201
	resource = created.json()
	assert resource["name"] == "reports"
	resource_id = resource["id"]

	retrieved = await client.get(f"/resources/{resource_id}", headers=super_admin_headers)
	assert retrieved.status_code == 200
	assert retrieved.json()["id"] == resource_id

	listed = await client.get("/resources", headers=super_admin_headers)
	assert listed.status_code == 200
	items = listed.json()["items"]
	assert any(item["id"] == resource_id for item in items)

	updated = await client.put(
		f"/resources/{resource_id}",
		json={"description": "Quarterly"},
		headers=super_admin_headers,
	)
	assert updated.status_code == 200
	assert updated.json()["description"] == "Quarterly"

	deleted = await client.delete(f"/resources/{resource_id}", headers=super_admin_headers)
	assert deleted.status_code == 204

	not_found = await client.get(f"/resources/{resource_id}", headers=super_admin_headers)
	assert not_found.status_code == 404


@pytest.mark.asyncio
async def test_role_permission_user_crud_flow(client, super_admin_headers):
	resource_resp = await client.post("/resources", json={"name": "inventory"}, headers=super_admin_headers)
	assert resource_resp.status_code == 201
	resource_id = resource_resp.json()["id"]

	role_resp = await client.post("/roles", json={"name": "manager"}, headers=super_admin_headers)
	assert role_resp.status_code == 201
	role_id = role_resp.json()["id"]

	role_list = await client.get("/roles", headers=super_admin_headers)
	assert any(item["id"] == role_id for item in role_list.json()["items"])

	per_resp = await client.post(
		"/permissions",
		json={"role_id": role_id, "resource_id": resource_id, "actions": 1},
		headers=super_admin_headers,
	)
	assert per_resp.status_code == 201
	permission_id = per_resp.json()["id"]

	per_list = await client.get("/permissions", headers=super_admin_headers)
	assert any(item["id"] == permission_id for item in per_list.json()["items"])

	per_update = await client.put(
		f"/permissions/{permission_id}",
		json={"actions": 3},
		headers=super_admin_headers,
	)
	assert per_update.status_code == 200
	assert per_update.json()["actions"] == 3

	user_resp = await client.post(
		"/users",
		json={
			"username": "managed",
			"email": "managed@example.com",
			"password": "pass1234",
			"role_id": role_id,
		},
		headers=super_admin_headers,
	)
	assert user_resp.status_code == 201
	user_id = user_resp.json()["id"]

	role_delete_block = await client.delete(f"/roles/{role_id}", headers=super_admin_headers)
	assert role_delete_block.status_code == 400
	assert role_delete_block.json()["detail"] == "role_in_use"

	user_list = await client.get("/users", headers=super_admin_headers)
	assert any(item["id"] == user_id for item in user_list.json()["items"])

	user_update = await client.put(
		f"/users/{user_id}",
		json={"is_active": False},
		headers=super_admin_headers,
	)
	assert user_update.status_code == 200
	assert user_update.json()["is_active"] is False

	user_delete = await client.delete(f"/users/{user_id}", headers=super_admin_headers)
	assert user_delete.status_code == 204

	per_delete = await client.delete(f"/permissions/{permission_id}", headers=super_admin_headers)
	assert per_delete.status_code == 204

	role_delete = await client.delete(f"/roles/{role_id}", headers=super_admin_headers)
	assert role_delete.status_code == 204


@pytest.mark.asyncio
async def test_get_permission_actions_endpoint(client, super_admin_headers):
	"""Test the /permissions/actions endpoint"""
	resp = await client.get("/permissions/actions", headers=super_admin_headers)
	assert resp.status_code == 200
	data = resp.json()
	assert "actions" in data
	actions = data["actions"]
	assert len(actions) >= 3
	
	# Check that READ, WRITE, DELETE are present
	action_keys = [a["key"] for a in actions]
	assert "READ" in action_keys
	assert "WRITE" in action_keys
	assert "DELETE" in action_keys
	
	# Check structure
	for action in actions:
		assert "value" in action
		assert "label" in action
		assert "key" in action


@pytest.mark.asyncio
async def test_resource_error_handling(client, super_admin_headers):
	"""Test error cases for resource endpoints"""
	
	# Get non-existent resource
	resp = await client.get("/resources/99999", headers=super_admin_headers)
	assert resp.status_code == 404
	assert resp.json()["detail"] == "not_found"
	
	# Create duplicate resource
	await client.post("/resources", json={"name": "duplicate_test"}, headers=super_admin_headers)
	dup_resp = await client.post("/resources", json={"name": "duplicate_test"}, headers=super_admin_headers)
	assert dup_resp.status_code == 400
	assert dup_resp.json()["detail"] == "resource_exists"
	
	# Update to duplicate name
	res1 = await client.post("/resources", json={"name": "res1"}, headers=super_admin_headers)
	res2 = await client.post("/resources", json={"name": "res2"}, headers=super_admin_headers)
	res1_id = res1.json()["id"]
	
	update_dup = await client.put(f"/resources/{res1_id}", json={"name": "res2"}, headers=super_admin_headers)
	assert update_dup.status_code == 400
	assert update_dup.json()["detail"] == "resource_exists"
	
	# Update non-existent
	update_404 = await client.put("/resources/99999", json={"name": "new"}, headers=super_admin_headers)
	assert update_404.status_code == 404
	
	# Delete non-existent
	del_404 = await client.delete("/resources/99999", headers=super_admin_headers)
	assert del_404.status_code == 404


@pytest.mark.asyncio
async def test_role_error_handling(client, super_admin_headers):
	"""Test error cases for role endpoints"""
	
	# Get non-existent role
	resp = await client.get("/roles/99999", headers=super_admin_headers)
	assert resp.status_code == 404
	
	# Create duplicate role
	await client.post("/roles", json={"name": "duplicate_role"}, headers=super_admin_headers)
	dup_resp = await client.post("/roles", json={"name": "duplicate_role"}, headers=super_admin_headers)
	assert dup_resp.status_code == 400
	assert dup_resp.json()["detail"] == "role_exists"
	
	# Try to create protected role name
	protected_resp = await client.post("/roles", json={"name": "SuperAdmin"}, headers=super_admin_headers)
	assert protected_resp.status_code == 400
	assert protected_resp.json()["detail"] == "role_protected"
	
	# Update to duplicate name
	role1 = await client.post("/roles", json={"name": "role1"}, headers=super_admin_headers)
	role2 = await client.post("/roles", json={"name": "role2"}, headers=super_admin_headers)
	role1_id = role1.json()["id"]
	
	update_dup = await client.put(f"/roles/{role1_id}", json={"name": "role2"}, headers=super_admin_headers)
	assert update_dup.status_code == 400
	
	# Update non-existent
	update_404 = await client.put("/roles/99999", json={"name": "new"}, headers=super_admin_headers)
	assert update_404.status_code == 404
	
	# Delete non-existent
	del_404 = await client.delete("/roles/99999", headers=super_admin_headers)
	assert del_404.status_code == 404


@pytest.mark.asyncio
async def test_permission_error_handling(client, super_admin_headers):
	"""Test error cases for permission endpoints"""
	from app.models import Resource, Role
	
	resource = await Resource.create(name="test_perm_res")
	role = await Role.create(name="test_perm_role")
	
	# Get non-existent permission
	resp = await client.get("/permissions/99999", headers=super_admin_headers)
	assert resp.status_code == 404
	
	# Create permission with invalid role
	invalid_role = await client.post(
		"/permissions",
		json={"role_id": 99999, "resource_id": resource.id, "actions": 1},
		headers=super_admin_headers
	)
	assert invalid_role.status_code == 404
	
	# Create permission with invalid resource
	invalid_res = await client.post(
		"/permissions",
		json={"role_id": role.id, "resource_id": 99999, "actions": 1},
		headers=super_admin_headers
	)
	assert invalid_res.status_code == 404
	
	# Create duplicate permission
	await client.post(
		"/permissions",
		json={"role_id": role.id, "resource_id": resource.id, "actions": 1},
		headers=super_admin_headers
	)
	dup_perm = await client.post(
		"/permissions",
		json={"role_id": role.id, "resource_id": resource.id, "actions": 2},
		headers=super_admin_headers
	)
	assert dup_perm.status_code == 400
	assert dup_perm.json()["detail"] == "permission_exists"
	
	# Update non-existent permission
	update_404 = await client.put("/permissions/99999", json={"actions": 3}, headers=super_admin_headers)
	assert update_404.status_code == 404
	
	# Delete non-existent permission
	del_404 = await client.delete("/permissions/99999", headers=super_admin_headers)
	assert del_404.status_code == 404


@pytest.mark.asyncio
async def test_user_admin_error_handling(client, super_admin_headers):
	"""Test error cases for user admin endpoints"""
	from app.models import Role
	
	role = await Role.create(name="test_user_role")
	
	# Get non-existent user
	resp = await client.get("/users/99999", headers=super_admin_headers)
	assert resp.status_code == 404
	
	# Create user with duplicate username
	await client.post(
		"/users",
		json={"username": "dupuser", "email": "user1@example.com", "password": "pass1234", "role_id": role.id},
		headers=super_admin_headers
	)
	dup_user = await client.post(
		"/users",
		json={"username": "dupuser", "email": "user2@example.com", "password": "pass1234", "role_id": role.id},
		headers=super_admin_headers
	)
	assert dup_user.status_code == 400
	assert dup_user.json()["detail"] == "username_taken"
	
	# Create user with duplicate email
	dup_email = await client.post(
		"/users",
		json={"username": "other", "email": "user1@example.com", "password": "pass1234", "role_id": role.id},
		headers=super_admin_headers
	)
	assert dup_email.status_code == 400
	assert dup_email.json()["detail"] == "email_taken"
	
	# Create user with invalid role
	invalid_role = await client.post(
		"/users",
		json={"username": "newuser", "email": "new@example.com", "password": "pass1234", "role_id": 99999},
		headers=super_admin_headers
	)
	assert invalid_role.status_code == 404
	assert invalid_role.json()["detail"] == "role_not_found"
	
	# Update non-existent user
	update_404 = await client.put("/users/99999", json={"username": "new"}, headers=super_admin_headers)
	assert update_404.status_code == 404
	
	# Delete non-existent user
	del_404 = await client.delete("/users/99999", headers=super_admin_headers)
	assert del_404.status_code == 404


@pytest.mark.asyncio
async def test_read_specific_role_and_permission(client, super_admin_headers):
	"""Test reading specific role and permission by ID"""
	from app.models import Resource
	
	# Create and read role
	role_resp = await client.post("/roles", json={"name": "testrole", "description": "Test"}, headers=super_admin_headers)
	role_id = role_resp.json()["id"]
	
	read_role = await client.get(f"/roles/{role_id}", headers=super_admin_headers)
	assert read_role.status_code == 200
	assert read_role.json()["id"] == role_id
	assert read_role.json()["name"] == "testrole"
	
	# Create and read permission
	resource = await Resource.create(name="testreadres")
	perm_resp = await client.post(
		"/permissions",
		json={"role_id": role_id, "resource_id": resource.id, "actions": 5},
		headers=super_admin_headers
	)
	perm_id = perm_resp.json()["id"]
	
	read_perm = await client.get(f"/permissions/{perm_id}", headers=super_admin_headers)
	assert read_perm.status_code == 200
	assert read_perm.json()["id"] == perm_id
	assert read_perm.json()["actions"] == 5


@pytest.mark.asyncio
async def test_read_specific_user(client, super_admin_headers):
	"""Test reading specific user by ID"""
	from app.models import Role
	
	role = await Role.create(name="readuserrole")
	user_resp = await client.post(
		"/users",
		json={"username": "readuser", "email": "readuser@example.com", "password": "pass1234", "role_id": role.id},
		headers=super_admin_headers
	)
	user_id = user_resp.json()["id"]
	
	read_user = await client.get(f"/users/{user_id}", headers=super_admin_headers)
	assert read_user.status_code == 200
	assert read_user.json()["id"] == user_id
	assert read_user.json()["username"] == "readuser"
	assert read_user.json()["role_name"] == "readuserrole"


@pytest.mark.asyncio
async def test_pagination_parameters(client, super_admin_headers):
	"""Test pagination with limit and offset parameters"""
	from app.models import Resource
	
	# Create multiple resources
	for i in range(15):
		await Resource.create(name=f"pageres{i}")
	
	# Test default pagination
	resp_default = await client.get("/resources", headers=super_admin_headers)
	assert resp_default.status_code == 200
	
	# Test with custom limit
	resp_limit = await client.get("/resources?limit=5", headers=super_admin_headers)
	assert resp_limit.status_code == 200
	assert len(resp_limit.json()["items"]) <= 5
	assert resp_limit.json()["limit"] == 5
	
	# Test with offset
	resp_offset = await client.get("/resources?offset=10", headers=super_admin_headers)
	assert resp_offset.status_code == 200
	assert resp_offset.json()["offset"] == 10
	
	# Test with both limit and offset
	resp_both = await client.get("/resources?limit=3&offset=5", headers=super_admin_headers)
	assert resp_both.status_code == 200
	assert resp_both.json()["limit"] == 3
	assert resp_both.json()["offset"] == 5