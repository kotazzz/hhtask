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