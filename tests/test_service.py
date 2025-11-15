import pytest

from app.models import Resource, Permission, User
from app.service import DEFAULT_ADMIN_ROLE, DEFAULT_USER_ROLE
from app import service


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
