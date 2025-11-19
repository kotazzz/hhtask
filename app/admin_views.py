from fastapi import APIRouter, Depends, HTTPException, Query, status

from app import schemas, service
from app.dependencies import require_super_admin
from app.models import Permission, PermissionActions, Resource, Role, User

ERROR_STATUS_MAP = {
    "not_found": status.HTTP_404_NOT_FOUND,
    "role_not_found": status.HTTP_404_NOT_FOUND,
}


def _handle_error(exc: ValueError) -> None:
    msg = str(exc)
    code = ERROR_STATUS_MAP.get(msg, status.HTTP_400_BAD_REQUEST)
    raise HTTPException(status_code=code, detail=msg)


def _resource_out(instance: Resource) -> schemas.ResourceResponse:
    return schemas.ResourceResponse(
        id=instance.id,
        name=instance.name,
        description=instance.description,
        created_at=instance.created_at,
        updated_at=instance.updated_at,
    )


def _role_out(instance: Role) -> schemas.RoleResponse:
    return schemas.RoleResponse(
        id=instance.id,
        name=instance.name,
        description=instance.description,
        created_at=instance.created_at,
        updated_at=instance.updated_at,
    )


def _permission_out(instance: Permission) -> schemas.PermissionResponse:
    return schemas.PermissionResponse(
        id=instance.id,
        role_id=instance.role_id,
        resource_id=instance.resource_id,
        actions=instance.actions,
        created_at=instance.created_at,
        updated_at=instance.updated_at,
    )


def _user_out(instance: User) -> schemas.UserAdminResponse:
    role = getattr(instance, "role", None)
    return schemas.UserAdminResponse(
        id=instance.id,
        username=instance.username,
        email=instance.email,
        role_id=instance.role_id,
        role_name=role.name if role else "",
        is_active=instance.is_active,
        created_at=instance.created_at,
        updated_at=instance.updated_at,
    )


resources_router = APIRouter(
    prefix="/resources",
    tags=["resources"],
    dependencies=[Depends(require_super_admin)],
)


@resources_router.post("", response_model=schemas.ResourceResponse, status_code=status.HTTP_201_CREATED)
async def create_resource(payload: schemas.ResourceCreate):
    try:
        resource = await service.create_resource(payload.name, payload.description)
    except ValueError as exc:
        _handle_error(exc)
    return _resource_out(resource)


@resources_router.get("/{resource_id}", response_model=schemas.ResourceResponse)
async def read_resource(resource_id: int):
    try:
        resource = await service.get_resource(resource_id)
    except ValueError as exc:
        _handle_error(exc)
    return _resource_out(resource)


@resources_router.get("", response_model=schemas.ResourceListResponse)
async def list_resources(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    total, items = await service.list_resources(limit, offset)
    return schemas.ResourceListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[_resource_out(item) for item in items],
    )


@resources_router.put("/{resource_id}", response_model=schemas.ResourceResponse)
async def update_resource(resource_id: int, payload: schemas.ResourceUpdate):
    try:
        resource = await service.update_resource(resource_id, name=payload.name, description=payload.description)
    except ValueError as exc:
        _handle_error(exc)
    return _resource_out(resource)


@resources_router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resource(resource_id: int):
    try:
        await service.delete_resource(resource_id)
    except ValueError as exc:
        _handle_error(exc)
    return None


roles_router = APIRouter(
    prefix="/roles",
    tags=["roles"],
    dependencies=[Depends(require_super_admin)],
)


@roles_router.post("", response_model=schemas.RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(payload: schemas.RoleCreate):
    try:
        role = await service.create_role(payload.name, payload.description)
    except ValueError as exc:
        _handle_error(exc)
    return _role_out(role)


@roles_router.get("/{role_id}", response_model=schemas.RoleResponse)
async def read_role(role_id: int):
    try:
        role = await service.get_role(role_id)
    except ValueError as exc:
        _handle_error(exc)
    return _role_out(role)


@roles_router.get("", response_model=schemas.RoleListResponse)
async def list_roles(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    total, items = await service.list_roles(limit, offset)
    return schemas.RoleListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[_role_out(item) for item in items],
    )


@roles_router.put("/{role_id}", response_model=schemas.RoleResponse)
async def update_role(role_id: int, payload: schemas.RoleUpdate):
    try:
        role = await service.update_role(role_id, name=payload.name, description=payload.description)
    except ValueError as exc:
        _handle_error(exc)
    return _role_out(role)


@roles_router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(role_id: int):
    try:
        await service.delete_role(role_id)
    except ValueError as exc:
        _handle_error(exc)
    return None


permissions_router = APIRouter(
    prefix="/permissions",
    tags=["permissions"],
    dependencies=[Depends(require_super_admin)],
)


@permissions_router.get("/actions", response_model=schemas.PermissionActionsResponse)
async def get_permission_actions():
    """Получить список доступных прав доступа с читаемыми именами"""
    action_names = {
        PermissionActions.READ: "Чтение",
        PermissionActions.WRITE: "Запись",
        PermissionActions.DELETE: "Удаление",
    }
    actions = [
        schemas.PermissionActionSchema(
            value=action.value,
            label=action_names.get(action, action.name),
            key=action.name,
        )
        for action in PermissionActions
    ]
    return schemas.PermissionActionsResponse(actions=actions)


@permissions_router.post("", response_model=schemas.PermissionResponse, status_code=status.HTTP_201_CREATED)
async def create_permission(payload: schemas.PermissionCreate):
    try:
        permission = await service.create_permission(payload.role_id, payload.resource_id, payload.actions)
    except ValueError as exc:
        _handle_error(exc)
    return _permission_out(permission)


@permissions_router.get("/{permission_id}", response_model=schemas.PermissionResponse)
async def read_permission(permission_id: int):
    try:
        permission = await service.get_permission(permission_id)
    except ValueError as exc:
        _handle_error(exc)
    return _permission_out(permission)


@permissions_router.get("", response_model=schemas.PermissionListResponse)
async def list_permissions(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    total, items = await service.list_permissions(limit, offset)
    return schemas.PermissionListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[_permission_out(item) for item in items],
    )


@permissions_router.put("/{permission_id}", response_model=schemas.PermissionResponse)
async def update_permission(permission_id: int, payload: schemas.PermissionUpdate):
    try:
        permission = await service.update_permission(
            permission_id,
            role_id=payload.role_id,
            resource_id=payload.resource_id,
            actions=payload.actions,
        )
    except ValueError as exc:
        _handle_error(exc)
    return _permission_out(permission)


@permissions_router.delete("/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_permission(permission_id: int):
    try:
        await service.delete_permission(permission_id)
    except ValueError as exc:
        _handle_error(exc)
    return None


users_router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(require_super_admin)],
)


@users_router.post("", response_model=schemas.UserAdminResponse, status_code=status.HTTP_201_CREATED)
async def create_user(payload: schemas.UserAdminCreate):
    try:
        user = await service.create_user_admin(
            username=payload.username,
            email=payload.email,
            password=payload.password,
            role_id=payload.role_id,
            is_active=payload.is_active,
        )
    except ValueError as exc:
        _handle_error(exc)
    return _user_out(user)


@users_router.get("/{user_id}", response_model=schemas.UserAdminResponse)
async def read_user(user_id: int):
    try:
        user = await service.get_user_admin(user_id)
    except ValueError as exc:
        _handle_error(exc)
    return _user_out(user)


@users_router.get("", response_model=schemas.UserAdminListResponse)
async def list_users(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    total, items = await service.list_users(limit, offset)
    return schemas.UserAdminListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[_user_out(item) for item in items],
    )


@users_router.put("/{user_id}", response_model=schemas.UserAdminResponse)
async def update_user(user_id: int, payload: schemas.UserAdminUpdate):
    try:
        user = await service.update_user_admin(
            user_id,
            username=payload.username,
            email=payload.email,
            password=payload.password,
            role_id=payload.role_id,
            is_active=payload.is_active,
        )
    except ValueError as exc:
        _handle_error(exc)
    return _user_out(user)


@users_router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    try:
        await service.delete_user_admin(user_id)
    except ValueError as exc:
        _handle_error(exc)
    return None
