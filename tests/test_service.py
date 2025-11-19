import pytest

from app.models import Resource, Permission, User, Role
from app.service import DEFAULT_ADMIN_ROLE, DEFAULT_USER_ROLE, SUPER_ADMIN_ROLE
from app import service
from app.security import decode_token


@pytest.mark.asyncio
async def test_create_default_roles_assigns_admin_permissions(db):
	await Resource.create(name="products")
	roles = await service.create_default_roles()
	admin = roles[DEFAULT_ADMIN_ROLE]
	permissions = await Permission.filter(role=admin)
	assert len(permissions) == 1
	assert permissions[0].actions == service.ADMIN_ACTIONS_MASK


@pytest.mark.asyncio
async def test_register_user_creates_user_with_default_role(db):
	await Resource.create(name="orders")
	user = await service.register_user("alice", "alice@example.com", "pass1234")
	assert isinstance(user, User)
	assert user.role.name == DEFAULT_USER_ROLE
	with pytest.raises(ValueError):
		await service.register_user("alice", "other@example.com", "pass1234")
	with pytest.raises(ValueError):
		await service.register_user("bob", "alice@example.com", "pass1234")


@pytest.mark.asyncio
async def test_authenticate_user_validates_password(db):
	await Resource.create(name="clients")
	await service.register_user("bob", "bob@example.com", "pass1234")
	user = await service.authenticate_user("bob", "pass1234")
	assert user.username == "bob"
	with pytest.raises(ValueError):
		await service.authenticate_user("bob", "wrong")
	with pytest.raises(ValueError):
		await service.authenticate_user("ghost", "pass1234")


@pytest.mark.asyncio
async def test_issue_token_pair_returns_tokens(db):
	await Resource.create(name="reports")
	user = await service.register_user("carol", "carol@example.com", "pass1234")
	tokens = await service.issue_token_pair(user)
	assert tokens["token_type"] == "bearer"
	assert "access_token" in tokens
	assert "refresh_token" in tokens
	assert isinstance(tokens["access_token"], str)
	assert isinstance(tokens["refresh_token"], str)


@pytest.mark.asyncio
async def test_profile_crud_and_password_change_and_refresh(db):
	await Resource.create(name="inventory")
	user = await service.register_user("mark", "mark@example.com", "pass1234")
	profile = await service.get_user_profile(user.id)
	assert profile.username == "mark"
	updated = await service.update_user_profile(user.id, username="mark2")
	assert updated.username == "mark2"
	# second update with same username is a no-op
	updated_again = await service.update_user_profile(user.id, username="mark2")
	assert updated_again.username == "mark2"
	new_tokens = await service.change_user_password(user.id, "pass1234", "newpass123")
	dec = decode_token(new_tokens["access_token"])  # ensure token version updated
	user = await User.get(id=user.id)  # refresh instance to see updated token_version
	assert dec["tv"] == user.token_version
	refreshed = await service.refresh_tokens(new_tokens["refresh_token"])
	assert refreshed["token_type"] == "bearer"
	await service.soft_delete_user(user.id)
	with pytest.raises(ValueError):
		await service.get_user_profile(user.id)
	with pytest.raises(ValueError):
		await service.refresh_tokens(new_tokens["refresh_token"])  # inactive now


@pytest.mark.asyncio
async def test_ensure_super_admin_user_and_role_guards(db):
	await Resource.create(name="analytics")
	user = await service.ensure_super_admin_user("root", "rootpass123", "root@example.com")
	assert user.role.name == service.SUPER_ADMIN_ROLE
	updated = await service.ensure_super_admin_user("root", "rootpass456", "root@example.com")
	assert updated.token_version > user.token_version
	with pytest.raises(ValueError):
		await service.create_role(service.SUPER_ADMIN_ROLE)
	with pytest.raises(ValueError):
		await service.delete_role(user.role_id)


@pytest.mark.asyncio
async def test_resource_crud_operations(db):
	# Test create_resource
	resource = await service.create_resource("products", "Product catalog")
	assert resource.name == "products"
	assert resource.description == "Product catalog"
	
	# Duplicate resource name
	with pytest.raises(ValueError) as exc:
		await service.create_resource("products")
	assert str(exc.value) == "resource_exists"
	
	# Test get_resource
	fetched = await service.get_resource(resource.id)
	assert fetched.id == resource.id
	
	# Get non-existent resource
	with pytest.raises(ValueError):
		await service.get_resource(99999)
	
	# Test list_resources
	await service.create_resource("orders", "Orders list")
	total, items = await service.list_resources(10, 0)
	assert total >= 2
	assert len(items) >= 2
	
	# Test pagination
	total2, items2 = await service.list_resources(1, 1)
	assert total2 == total
	assert len(items2) == 1
	
	# Test update_resource
	updated = await service.update_resource(resource.id, name="products_new", description="Updated desc")
	assert updated.name == "products_new"
	assert updated.description == "Updated desc"
	
	# Update with same name (should work)
	updated2 = await service.update_resource(resource.id, name="products_new")
	assert updated2.name == "products_new"
	
	# Update with duplicate name
	orders_res = await Resource.get(name="orders")
	with pytest.raises(ValueError) as exc:
		await service.update_resource(resource.id, name="orders")
	assert str(exc.value) == "resource_exists"
	
	# Test delete_resource
	await service.delete_resource(orders_res.id)
	with pytest.raises(ValueError):
		await service.get_resource(orders_res.id)


@pytest.mark.asyncio
async def test_role_crud_operations(db):
	await Resource.create(name="inventory")
	
	# Test create_role
	role = await service.create_role("manager", "Manager role")
	assert role.name == "manager"
	assert role.description == "Manager role"
	
	# Duplicate role name
	with pytest.raises(ValueError) as exc:
		await service.create_role("manager")
	assert str(exc.value) == "role_exists"
	
	# Test get_role
	fetched = await service.get_role(role.id)
	assert fetched.id == role.id
	
	# Get non-existent role
	with pytest.raises(ValueError):
		await service.get_role(99999)
	
	# Test list_roles
	await service.create_role("viewer")
	total, items = await service.list_roles(10, 0)
	assert total >= 2
	assert any(r.name == "manager" for r in items)
	
	# Test update_role
	updated = await service.update_role(role.id, name="senior_manager", description="Senior")
	assert updated.name == "senior_manager"
	assert updated.description == "Senior"
	
	# Try to update protected role
	super_admin = await service.ensure_super_admin_user("admin", "pass")
	with pytest.raises(ValueError) as exc:
		await service.update_role(super_admin.role_id, name="newname")
	assert str(exc.value) == "role_protected"
	
	# Update role with duplicate name
	viewer_role = await Role.get(name="viewer")
	with pytest.raises(ValueError) as exc:
		await service.update_role(role.id, name="viewer")
	assert str(exc.value) == "role_exists"
	
	# Try to update to protected name
	with pytest.raises(ValueError) as exc:
		await service.update_role(role.id, name=service.SUPER_ADMIN_ROLE)
	assert str(exc.value) == "role_protected"
	
	# Test delete_role
	await service.delete_role(viewer_role.id)
	with pytest.raises(ValueError):
		await service.get_role(viewer_role.id)


@pytest.mark.asyncio
async def test_permission_crud_operations(db):
	resource = await Resource.create(name="reports")
	role = await Role.create(name="analyst")
	
	# Test create_permission
	perm = await service.create_permission(role.id, resource.id, 3)
	assert perm.role_id == role.id
	assert perm.resource_id == resource.id
	assert perm.actions == 3
	
	# Duplicate permission
	with pytest.raises(ValueError) as exc:
		await service.create_permission(role.id, resource.id, 7)
	assert str(exc.value) == "permission_exists"
	
	# Invalid role or resource
	with pytest.raises(ValueError):
		await service.create_permission(99999, resource.id, 1)
	with pytest.raises(ValueError):
		await service.create_permission(role.id, 99999, 1)
	
	# Try to create permission for protected role
	super_admin = await service.ensure_super_admin_user("sa", "pass")
	with pytest.raises(ValueError) as exc:
		await service.create_permission(super_admin.role_id, resource.id, 1)
	assert str(exc.value) == "role_protected"
	
	# Test get_permission
	fetched = await service.get_permission(perm.id)
	assert fetched.id == perm.id
	
	with pytest.raises(ValueError):
		await service.get_permission(99999)
	
	# Test list_permissions
	resource2 = await Resource.create(name="docs")
	await service.create_permission(role.id, resource2.id, 1)
	total, items = await service.list_permissions(10, 0)
	assert total >= 2
	
	# Test update_permission - actions only
	updated = await service.update_permission(perm.id, actions=7)
	assert updated.actions == 7
	
	# Update role and resource
	new_role = await Role.create(name="newrole")
	new_resource = await Resource.create(name="newres")
	updated2 = await service.update_permission(perm.id, role_id=new_role.id, resource_id=new_resource.id)
	assert updated2.role_id == new_role.id
	assert updated2.resource_id == new_resource.id
	
	# Try to update to protected role
	with pytest.raises(ValueError) as exc:
		await service.update_permission(perm.id, role_id=super_admin.role_id)
	assert str(exc.value) == "role_protected"
	
	# Try to update with invalid role/resource
	with pytest.raises(ValueError):
		await service.update_permission(perm.id, role_id=99999)
	with pytest.raises(ValueError):
		await service.update_permission(perm.id, resource_id=99999)
	
	# Try to create duplicate via update
	perm2 = await Permission.filter(role=role, resource=resource2).first()
	# This update would change role+resource to existing combination (new_role, new_resource)
	# But we already updated perm to use new_role and new_resource, so updating perm2 to use them would conflict
	# Actually, let's create a fresh permission to test this properly
	third_res = await Resource.create(name="thirdres")
	perm3 = await service.create_permission(role.id, third_res.id, 2)
	# Now try to update perm3 to have same role+resource as perm (which is now new_role+new_resource)
	with pytest.raises(ValueError) as exc:
		await service.update_permission(perm3.id, role_id=new_role.id, resource_id=new_resource.id)
	assert str(exc.value) == "permission_exists"
	
	# Try to update protected role's permission
	protected_perm = await Permission.filter(role=super_admin.role).first()
	if protected_perm:
		with pytest.raises(ValueError) as exc:
			await service.update_permission(protected_perm.id, actions=1)
		assert str(exc.value) == "role_protected"
	
	# Test delete_permission
	await service.delete_permission(perm.id)
	with pytest.raises(ValueError):
		await service.get_permission(perm.id)
	
	# Delete non-existent
	with pytest.raises(ValueError):
		await service.delete_permission(99999)
	
	# Try to delete protected role permission
	if protected_perm:
		with pytest.raises(ValueError) as exc:
			await service.delete_permission(protected_perm.id)
		assert str(exc.value) == "role_protected"


@pytest.mark.asyncio
async def test_admin_user_crud_operations(db):
	await Resource.create(name="items")
	role = await Role.create(name="staff")
	
	# Test create_user_admin
	user = await service.create_user_admin("john", "john@example.com", "pass1234", role.id, is_active=True)
	assert user.username == "john"
	assert user.email == "john@example.com"
	assert user.role_id == role.id
	assert user.is_active
	
	# Duplicate username
	with pytest.raises(ValueError) as exc:
		await service.create_user_admin("john", "other@example.com", "pass", role.id)
	assert str(exc.value) == "username_taken"
	
	# Duplicate email
	with pytest.raises(ValueError) as exc:
		await service.create_user_admin("other", "john@example.com", "pass", role.id)
	assert str(exc.value) == "email_taken"
	
	# Invalid role
	with pytest.raises(ValueError) as exc:
		await service.create_user_admin("new", "new@example.com", "pass", 99999)
	assert str(exc.value) == "role_not_found"
	
	# Try to create user with protected role
	super_admin = await service.ensure_super_admin_user("sa", "pass")
	with pytest.raises(ValueError) as exc:
		await service.create_user_admin("protected", "protected@example.com", "pass", super_admin.role_id)
	assert str(exc.value) == "role_protected"
	
	# Test get_user_admin
	fetched = await service.get_user_admin(user.id)
	assert fetched.id == user.id
	
	with pytest.raises(ValueError):
		await service.get_user_admin(99999)
	
	# Test list_users
	total, items = await service.list_users(10, 0)
	assert total >= 1
	assert any(u.username == "john" for u in items)
	
	# Test update_user_admin
	updated = await service.update_user_admin(
		user.id,
		username="john2",
		email="john2@example.com",
		is_active=False
	)
	assert updated.username == "john2"
	assert updated.email == "john2@example.com"
	assert not updated.is_active
	
	# Update password
	old_version = updated.token_version
	updated_pw = await service.update_user_admin(user.id, password="newpass")
	assert updated_pw.token_version > old_version
	
	# Update role
	new_role = await Role.create(name="newstaff")
	updated_role = await service.update_user_admin(user.id, role_id=new_role.id)
	assert updated_role.role_id == new_role.id
	
	# Try to update with duplicate username
	user2 = await service.create_user_admin("jane", "jane@example.com", "pass", role.id)
	with pytest.raises(ValueError) as exc:
		await service.update_user_admin(user2.id, username="john2")
	assert str(exc.value) == "username_taken"
	
	# Try to update with duplicate email
	with pytest.raises(ValueError) as exc:
		await service.update_user_admin(user2.id, email="john2@example.com")
	assert str(exc.value) == "email_taken"
	
	# Try to update to invalid role
	with pytest.raises(ValueError) as exc:
		await service.update_user_admin(user.id, role_id=99999)
	assert str(exc.value) == "role_not_found"
	
	# Try to update to protected role
	with pytest.raises(ValueError) as exc:
		await service.update_user_admin(user.id, role_id=super_admin.role_id)
	assert str(exc.value) == "role_protected"
	
	# Try to update protected user
	with pytest.raises(ValueError) as exc:
		await service.update_user_admin(super_admin.id, username="newname")
	assert str(exc.value) == "role_protected"
	
	# Test delete_user_admin
	await service.delete_user_admin(user2.id)
	with pytest.raises(ValueError):
		await service.get_user_admin(user2.id)
	
	# Delete non-existent
	with pytest.raises(ValueError):
		await service.delete_user_admin(99999)
	
	# Try to delete protected user
	with pytest.raises(ValueError) as exc:
		await service.delete_user_admin(super_admin.id)
	assert str(exc.value) == "role_protected"


@pytest.mark.asyncio
async def test_check_permission_function(db):
	from app.models import PermissionActions
	
	# Create resources and roles
	resource = await Resource.create(name="data")
	role = await Role.create(name="datauser")
	await Permission.create(role=role, resource=resource, actions=PermissionActions.READ.value | PermissionActions.WRITE.value)
	
	user = await User.create(username="testuser", email="test@example.com", hashed_password="hash", role=role)
	
	# Test check_permission with valid permission
	has_read = await service.check_permission(user, resource.id, PermissionActions.READ)
	assert has_read
	
	has_write = await service.check_permission(user, resource.id, PermissionActions.WRITE)
	assert has_write
	
	has_delete = await service.check_permission(user, resource.id, PermissionActions.DELETE)
	assert not has_delete
	
	# Test with non-existent resource
	with pytest.raises(ValueError) as exc:
		await service.check_permission(user, 99999, PermissionActions.READ)
	assert str(exc.value) == "resource_not_found"
	
	# Test with super admin
	super_admin = await service.ensure_super_admin_user("superadm", "pass")
	has_all = await service.check_permission(super_admin, resource.id, PermissionActions.READ)
	assert has_all


@pytest.mark.asyncio
async def test_list_available_resources(db):
	from app.models import PermissionActions
	
	# Create resources
	res1 = await Resource.create(name="res1")
	res2 = await Resource.create(name="res2")
	res3 = await Resource.create(name="res3")
	
	# Create role with permission to res1 and res2
	role = await Role.create(name="limited")
	await Permission.create(role=role, resource=res1, actions=PermissionActions.READ.value)
	await Permission.create(role=role, resource=res2, actions=PermissionActions.READ.value | PermissionActions.WRITE.value)
	# res3 has no permission
	
	user = await User.create(username="limuser", email="lim@example.com", hashed_password="hash", role=role)
	
	# List available resources
	total, items = await service.list_available_resources(user, 10, 0)
	assert total == 2
	assert len(items) == 2
	item_ids = [r.id for r in items]
	assert res1.id in item_ids
	assert res2.id in item_ids
	assert res3.id not in item_ids
	
	# Check user_actions attribute
	for item in items:
		if item.id == res1.id:
			assert item.user_actions == PermissionActions.READ.value
		elif item.id == res2.id:
			assert item.user_actions == (PermissionActions.READ.value | PermissionActions.WRITE.value)
	
	# Test pagination
	total2, items2 = await service.list_available_resources(user, 1, 0)
	assert total2 == 2
	assert len(items2) == 1
	
	# Test super admin sees all
	super_admin = await service.ensure_super_admin_user("sa", "pass")
	total_admin, items_admin = await service.list_available_resources(super_admin, 10, 0)
	assert total_admin >= 3
	all_actions = PermissionActions.READ | PermissionActions.WRITE | PermissionActions.DELETE
	for item in items_admin:
		assert item.user_actions == all_actions.value


@pytest.mark.asyncio
async def test_ensure_super_admin_email_conflict(db):
	await Resource.create(name="test")
	
	# Create regular user with email
	role = await Role.create(name="regular")
	await User.create(username="regular", email="conflict@example.com", hashed_password="hash", role=role)
	
	# Try to create super admin with same email
	with pytest.raises(ValueError) as exc:
		await service.ensure_super_admin_user("newadmin", "pass", "conflict@example.com")
	assert str(exc.value) == "email_taken"
	
	# Create super admin
	admin = await service.ensure_super_admin_user("admin1", "pass", "admin1@example.com")
	
	# Try to update existing admin with conflicting email
	with pytest.raises(ValueError) as exc:
		await service.ensure_super_admin_user("admin1", "pass", "conflict@example.com")
	assert str(exc.value) == "email_taken"


@pytest.mark.asyncio
async def test_mock_data_functions(db):
	# Test generate_mock_items
	total, items = service.generate_mock_items(1, 10, 0)
	assert total == 100
	assert len(items) == 10
	assert items[0]["id"] == 1
	assert items[0]["resource_id"] == 1
	
	# Test pagination
	total2, items2 = service.generate_mock_items(1, 5, 10)
	assert total2 == 100
	assert len(items2) == 5
	assert items2[0]["id"] == 11
	
	# Test get_mock_item
	item = service.get_mock_item(2, 50)
	assert item is not None
	assert item["id"] == 50
	assert item["resource_id"] == 2
	
	# Test out of range
	assert service.get_mock_item(1, 0) is None
	assert service.get_mock_item(1, 101) is None
