import pytest

from app.models import Resource, Permission, User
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
	assert user.role.name == SUPER_ADMIN_ROLE
	updated = await service.ensure_super_admin_user("root", "rootpass456", "root@example.com")
	assert updated.token_version > user.token_version
	with pytest.raises(ValueError):
		await service.create_role(SUPER_ADMIN_ROLE)
	with pytest.raises(ValueError):
		await service.delete_role(user.role_id)
