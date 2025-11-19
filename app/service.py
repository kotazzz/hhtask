from typing import Dict, List, Optional, Tuple

from tortoise.queryset import QuerySet

from app.models import Permission, PermissionActions, Resource, Role, User
from app.security import create_token_pair, get_password_hash, verify_password, decode_token, is_token_version_valid

DEFAULT_USER_ROLE = "User"
DEFAULT_ADMIN_ROLE = "Admin"
SUPER_ADMIN_ROLE = "SuperAdmin"

PROTECTED_ROLE_NAMES = {SUPER_ADMIN_ROLE}

SYSTEM_ROLE_RULES = {
	DEFAULT_USER_ROLE: {"grant_all_resources": False},
	DEFAULT_ADMIN_ROLE: {"grant_all_resources": True},
	SUPER_ADMIN_ROLE: {"grant_all_resources": False},
}

ADMIN_ACTIONS_MASK = 0
for action in PermissionActions:
	ADMIN_ACTIONS_MASK |= action.value


async def create_default_roles() -> Dict[str, Role]:
	roles: Dict[str, Role] = {}
	cached_resources: Optional[List[Resource]] = None
	for name, rule in SYSTEM_ROLE_RULES.items():
		role = await Role.get_or_none(name=name)
		if role is None:
			role = await Role.create(name=name)
			if rule["grant_all_resources"]:
				if cached_resources is None:
					cached_resources = await Resource.all()
				if cached_resources:
					await Permission.bulk_create(
						[Permission(role=role, resource=r, actions=ADMIN_ACTIONS_MASK) for r in cached_resources],
						ignore_conflicts=True,
					)
		roles[name] = role
	return roles


async def ensure_super_admin_user(username: str, password: str, email: Optional[str] = None) -> User:
	roles = await create_default_roles()
	super_admin_role = roles[SUPER_ADMIN_ROLE]
	resolved_email = email or f"{username}@example.com"
	user = await User.get_or_none(username=username)
	if user:
		if await User.filter(email=resolved_email).exclude(id=user.id).exists():
			raise ValueError("email_taken")
		user.email = resolved_email
		user.role = super_admin_role
		user.is_active = True
		user.hashed_password = get_password_hash(password)
		user.token_version += 1
		await user.save()
		await user.fetch_related("role")
		return user
	if await User.filter(email=resolved_email).exists():
		raise ValueError("email_taken")
	user = await User.create(
		username=username,
		email=resolved_email,
		hashed_password=get_password_hash(password),
		role=super_admin_role,
	)
	await user.fetch_related("role")
	return user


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


async def _paginate(query: QuerySet, limit: int, offset: int) -> Tuple[int, List]:
	total = await query.count()
	items = await query.offset(offset).limit(limit)
	return total, list(items)


# Resource CRUD
async def create_resource(name: str, description: Optional[str] = None) -> Resource:
	if await Resource.filter(name=name).exists():
		raise ValueError("resource_exists")
	return await Resource.create(name=name, description=description)


async def get_resource(resource_id: int) -> Resource:
	resource = await Resource.get_or_none(id=resource_id)
	if not resource:
		raise ValueError("not_found")
	return resource


async def list_resources(limit: int, offset: int) -> Tuple[int, List[Resource]]:
	query = Resource.all().order_by("id")
	return await _paginate(query, limit, offset)


async def update_resource(resource_id: int, *, name: Optional[str] = None, description: Optional[str] = None) -> Resource:
	resource = await get_resource(resource_id)
	if name and name != resource.name and await Resource.filter(name=name).exists():
		raise ValueError("resource_exists")
	if name:
		resource.name = name
	if description is not None:
		resource.description = description
	await resource.save()
	return resource


async def delete_resource(resource_id: int) -> None:
	resource = await get_resource(resource_id)
	await resource.delete()


# Role CRUD
async def create_role(name: str, description: Optional[str] = None) -> Role:
	if name in SYSTEM_ROLE_RULES:
		raise ValueError("role_protected")
	if await Role.filter(name=name).exists():
		raise ValueError("role_exists")
	return await Role.create(name=name, description=description)


async def get_role(role_id: int) -> Role:
	role = await Role.get_or_none(id=role_id)
	if not role:
		raise ValueError("not_found")
	return role


async def list_roles(limit: int, offset: int) -> Tuple[int, List[Role]]:
	query = Role.all().order_by("id")
	return await _paginate(query, limit, offset)


async def update_role(role_id: int, *, name: Optional[str] = None, description: Optional[str] = None) -> Role:
	role = await get_role(role_id)
	if role.name in PROTECTED_ROLE_NAMES:
		raise ValueError("role_protected")
	if name and name != role.name:
		if name in SYSTEM_ROLE_RULES:
			raise ValueError("role_protected")
		if await Role.filter(name=name).exists():
			raise ValueError("role_exists")
		role.name = name
	if description is not None:
		role.description = description
	await role.save()
	return role


async def delete_role(role_id: int) -> None:
	role = await get_role(role_id)
	if role.name in PROTECTED_ROLE_NAMES:
		raise ValueError("role_protected")
	if await User.filter(role=role).exists():
		raise ValueError("role_in_use")
	await role.delete()


# Permission CRUD
async def create_permission(role_id: int, resource_id: int, actions: int) -> Permission:
	role = await Role.get_or_none(id=role_id)
	resource = await Resource.get_or_none(id=resource_id)
	if not role or not resource:
		raise ValueError("not_found")
	if role.name in PROTECTED_ROLE_NAMES:
		raise ValueError("role_protected")
	if await Permission.filter(role=role, resource=resource).exists():
		raise ValueError("permission_exists")
	permission = await Permission.create(role=role, resource=resource, actions=actions)
	await permission.fetch_related("role", "resource")
	return permission


async def get_permission(permission_id: int) -> Permission:
	permission = await Permission.get_or_none(id=permission_id).prefetch_related("role", "resource")
	if not permission:
		raise ValueError("not_found")
	return permission


async def list_permissions(limit: int, offset: int) -> Tuple[int, List[Permission]]:
	query = Permission.all().prefetch_related("role", "resource").order_by("id")
	return await _paginate(query, limit, offset)


async def update_permission(
	permission_id: int,
	*,
	role_id: Optional[int] = None,
	resource_id: Optional[int] = None,
	actions: Optional[int] = None,
) -> Permission:
	permission = await Permission.get_or_none(id=permission_id)
	if not permission:
		raise ValueError("not_found")
	await permission.fetch_related("role", "resource")
	if permission.role.name in PROTECTED_ROLE_NAMES:
		raise ValueError("role_protected")
	if role_id and role_id != permission.role_id:
		new_role = await Role.get_or_none(id=role_id)
		if not new_role:
			raise ValueError("not_found")
		if new_role.name in PROTECTED_ROLE_NAMES:
			raise ValueError("role_protected")
		permission.role = new_role
	if resource_id and resource_id != permission.resource_id:
		new_resource = await Resource.get_or_none(id=resource_id)
		if not new_resource:
			raise ValueError("not_found")
		permission.resource = new_resource
	if await Permission.filter(role=permission.role, resource=permission.resource).exclude(id=permission.id).exists():
		raise ValueError("permission_exists")
	if actions is not None:
		permission.actions = actions
	await permission.save()
	await permission.fetch_related("role", "resource")
	return permission


async def delete_permission(permission_id: int) -> None:
	permission = await Permission.get_or_none(id=permission_id)
	if not permission:
		raise ValueError("not_found")
	await permission.fetch_related("role")
	if permission.role.name in PROTECTED_ROLE_NAMES:
		raise ValueError("role_protected")
	await permission.delete()


# Admin user CRUD
async def create_user_admin(
	username: str,
	email: str,
	password: str,
	role_id: int,
	is_active: bool = True,
) -> User:
	if await User.filter(username=username).exists():
		raise ValueError("username_taken")
	if await User.filter(email=email).exists():
		raise ValueError("email_taken")
	role = await Role.get_or_none(id=role_id)
	if not role:
		raise ValueError("role_not_found")
	if role.name in PROTECTED_ROLE_NAMES:
		raise ValueError("role_protected")
	user = await User.create(
		username=username,
		email=email,
		hashed_password=get_password_hash(password),
		role=role,
		is_active=is_active,
	)
	await user.fetch_related("role")
	return user


async def get_user_admin(user_id: int) -> User:
	user = await User.get_or_none(id=user_id).prefetch_related("role")
	if not user:
		raise ValueError("not_found")
	return user


async def list_users(limit: int, offset: int) -> Tuple[int, List[User]]:
	query = User.all().prefetch_related("role").order_by("id")
	return await _paginate(query, limit, offset)


async def update_user_admin(
	user_id: int,
	*,
	username: Optional[str] = None,
	email: Optional[str] = None,
	password: Optional[str] = None,
	role_id: Optional[int] = None,
	is_active: Optional[bool] = None,
) -> User:
	user = await User.get_or_none(id=user_id)
	if not user:
		raise ValueError("not_found")
	await user.fetch_related("role")
	if user.role.name in PROTECTED_ROLE_NAMES and (role_id or username or email or is_active is not None or password):
		raise ValueError("role_protected")
	if username and username != user.username:
		if await User.filter(username=username).exists():
			raise ValueError("username_taken")
		user.username = username
	if email and email != user.email:
		if await User.filter(email=email).exists():
			raise ValueError("email_taken")
		user.email = email
	if role_id and role_id != user.role_id:
		role = await Role.get_or_none(id=role_id)
		if not role:
			raise ValueError("role_not_found")
		if role.name in PROTECTED_ROLE_NAMES:
			raise ValueError("role_protected")
		user.role = role
	if password:
		user.hashed_password = get_password_hash(password)
		user.token_version += 1
	if is_active is not None:
		user.is_active = is_active
	await user.save()
	await user.fetch_related("role")
	return user


async def delete_user_admin(user_id: int) -> None:
	user = await User.get_or_none(id=user_id)
	if not user:
		raise ValueError("not_found")
	await user.fetch_related("role")
	if user.role.name in PROTECTED_ROLE_NAMES:
		raise ValueError("role_protected")
	await user.delete()


# Resource Access & Mock Data
async def check_permission(user: User, resource_id: int, action: PermissionActions) -> bool:
    if not getattr(user, "role", None):
        await user.fetch_related("role")
    
    if user.role.name == SUPER_ADMIN_ROLE:
        return True

    # Check if resource exists first (as per requirement: 404 if not found)
    if not await Resource.filter(id=resource_id).exists():
        raise ValueError("resource_not_found")

    # Check permission
    permission = await Permission.get_or_none(role=user.role, resource_id=resource_id)
    if not permission:
        return False
    
    return bool(permission.actions & action.value)


def generate_mock_items(resource_id: int, limit: int, offset: int) -> Tuple[int, List[Dict]]:
    # Mock data generation
    total = 100  # Fixed total for mock
    items = []
    # Adjust range to simulate pagination
    start = offset
    end = min(offset + limit, total)
    
    for i in range(start, end):
        items.append({
            "id": i + 1,
            "name": f"Resource {resource_id} Item #{i + 1}",
            "value": f"Value {i + 1} for Res {resource_id}",
            "resource_id": resource_id,
            "extra_info": f"Extra info {i + 1}"
        })
    
    return total, items

def get_mock_item(resource_id: int, item_id: int) -> Optional[Dict]:
    if item_id < 1 or item_id > 100:
        return None
    return {
        "id": item_id,
        "name": f"Resource {resource_id} Item #{item_id}",
        "value": f"Value {item_id} for Res {resource_id}",
        "resource_id": resource_id,
        "extra_info": f"Extra info {item_id}"
    }

async def list_available_resources(user: User, limit: int, offset: int) -> Tuple[int, List[Resource]]:
    if not getattr(user, "role", None):
        await user.fetch_related("role")
    
    if user.role.name == SUPER_ADMIN_ROLE:
        # Super admin has all permissions (READ | WRITE | DELETE)
        all_actions = PermissionActions.READ | PermissionActions.WRITE | PermissionActions.DELETE
        total, resources = await list_resources(limit, offset)
        for r in resources:
            r.user_actions = all_actions.value
        return total, resources
    
    # Filter permissions for the user's role that have READ access
    permissions = await Permission.filter(role=user.role).prefetch_related("resource")
    
    allowed_perms = [
        p for p in permissions 
        if p.actions & PermissionActions.READ.value
    ]
    
    allowed_resource_ids = [p.resource_id for p in allowed_perms]
    
    query = Resource.filter(id__in=allowed_resource_ids).order_by("id")
    total, resources = await _paginate(query, limit, offset)
    
    # Map actions to resources
    perm_map = {p.resource_id: p.actions for p in allowed_perms}
    for r in resources:
        r.user_actions = perm_map.get(r.id, 0)
        
    return total, resources
