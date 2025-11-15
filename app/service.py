from typing import Dict, Optional

from app.models import Permission, PermissionActions, Resource, Role, User
from app.security import create_token_pair, get_password_hash, verify_password, decode_token, is_token_version_valid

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


async def get_user_profile(user_id: int) -> User:
	user = await User.get_or_none(id=user_id).prefetch_related("role")
	if not user or not user.is_active:
		raise ValueError("not_found")
	return user


async def update_user_profile(user_id: int, *, username: Optional[str] = None, email: Optional[str] = None) -> User:
	user = await User.get_or_none(id=user_id).prefetch_related("role")
	if not user or not user.is_active:
		raise ValueError("not_found")
	if username and username != user.username:
		if await User.filter(username=username).exists():
			raise ValueError("username_taken")
		user.username = username
	if email and email != user.email:
		if await User.filter(email=email).exists():
			raise ValueError("email_taken")
		user.email = email
	await user.save()
	return user


async def soft_delete_user(user_id: int) -> None:
	user = await User.get_or_none(id=user_id)
	if not user or not user.is_active:
		raise ValueError("not_found")
	user.is_active = False
	user.token_version += 1
	await user.save()


async def change_user_password(user_id: int, current_password: str, new_password: str) -> Dict[str, str]:
	user = await User.get_or_none(id=user_id)
	if not user or not user.is_active:
		raise ValueError("not_found")
	if not verify_password(current_password, user.hashed_password):
		raise ValueError("invalid_password")
	user.hashed_password = get_password_hash(new_password)
	user.token_version += 1
	await user.save()
	return await issue_token_pair(user)


async def refresh_tokens(refresh_token: str) -> Dict[str, str]:
	try:
		decoded = decode_token(refresh_token)
	except Exception:
		raise ValueError("invalid_refresh")
	if decoded.get("type") != "refresh":
		raise ValueError("invalid_refresh")
	user_id = int(decoded.get("sub", 0))
	user = await User.get_or_none(id=user_id)
	if not user or not user.is_active:
		raise ValueError("invalid_refresh")
	if not is_token_version_valid(decoded, user.token_version):
		raise ValueError("invalid_refresh")
	return await issue_token_pair(user)
