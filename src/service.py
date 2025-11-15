from typing import Dict

from src.models import Permission, PermissionActions, Resource, Role, User
from src.security import create_token_pair, get_password_hash, verify_password

DEFAULT_USER_ROLE = "User"
DEFAULT_ADMIN_ROLE = "Admin"

ADMIN_ACTIONS_MASK = 0
for action in PermissionActions:
	ADMIN_ACTIONS_MASK |= action.value


async def create_default_roles() -> Dict[str, Role]:
	roles: Dict[str, Role] = {}
	for name in (DEFAULT_USER_ROLE, DEFAULT_ADMIN_ROLE):
		role = await Role.get_or_none(name=name)
		if role is None:
			role = await Role.create(name=name)
			if name == DEFAULT_ADMIN_ROLE:
				resources = await Resource.all()
				if resources:
					await Permission.bulk_create(
						[Permission(role=role, resource=r, actions=ADMIN_ACTIONS_MASK) for r in resources],
						ignore_conflicts=True,
					)
		roles[name] = role
	return roles


async def register_user(username: str, email: str, password: str) -> User:
	await create_default_roles()
	if await User.filter(username=username).exists():
		raise ValueError("username_taken")
	if await User.filter(email=email).exists():
		raise ValueError("email_taken")
	role = await Role.get(name=DEFAULT_USER_ROLE)
	user = await User.create(
		username=username,
		email=email,
		hashed_password=get_password_hash(password),
		role=role,
	)
	await user.fetch_related("role")
	return user


async def authenticate_user(username: str, password: str) -> User:
	user = await User.get_or_none(username=username).prefetch_related("role")
	if not user or not verify_password(password, user.hashed_password):
		raise ValueError("invalid_credentials")
	return user


async def issue_token_pair(user: User) -> Dict[str, str]:
	if not getattr(user, "role", None):
		await user.fetch_related("role")
	return create_token_pair(
		user.id,
		token_version=user.token_version,
	)
