from fastapi import APIRouter, Depends, HTTPException, status

from app import schemas, service
from app.dependencies import get_current_user
from app.models import User, PermissionActions, Permission


router = APIRouter(prefix="/auth")


@router.post("/register", response_model=schemas.TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: schemas.RegisterRequest):
	try:
		user = await service.register_user(payload.username, payload.email, payload.password)
	except ValueError as exc:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
	return await service.issue_token_pair(user)


@router.post("/login", response_model=schemas.TokenResponse)
async def login(payload: schemas.LoginRequest):
	try:
		user = await service.authenticate_user(payload.username, payload.password)
	except ValueError as exc:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))
	return await service.issue_token_pair(user)


@router.get("/profile", response_model=schemas.ProfileResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
	user = await service.get_user_profile(current_user.id)
	return schemas.ProfileResponse(
		id=user.id,
		username=user.username,
		email=user.email,
		is_active=user.is_active,
		role=user.role.name if getattr(user, "role", None) else "",
	)


@router.put("/profile", response_model=schemas.ProfileResponse)
async def update_profile(payload: schemas.ProfileUpdateRequest, current_user: User = Depends(get_current_user)):
	try:
		user = await service.update_user_profile(current_user.id, username=payload.username, email=payload.email)
	except ValueError as exc:
		code = status.HTTP_400_BAD_REQUEST if str(exc) in {"username_taken", "email_taken"} else status.HTTP_404_NOT_FOUND
		raise HTTPException(status_code=code, detail=str(exc))
	return schemas.ProfileResponse(
		id=user.id,
		username=user.username,
		email=user.email,
		is_active=user.is_active,
		role=user.role.name if getattr(user, "role", None) else "",
	)


@router.delete("/profile", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(current_user: User = Depends(get_current_user)):
	try:
		await service.soft_delete_user(current_user.id)
	except ValueError:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not_found")
	return None


@router.post("/change-password", response_model=schemas.TokenResponse)
async def change_password(payload: schemas.ChangePasswordRequest, current_user: User = Depends(get_current_user)):
	try:
		tokens = await service.change_user_password(current_user.id, payload.current_password, payload.new_password)
	except ValueError as exc:
		msg = str(exc)
		code = status.HTTP_400_BAD_REQUEST if msg in {"invalid_password"} else status.HTTP_404_NOT_FOUND
		raise HTTPException(status_code=code, detail=msg)
	return tokens


@router.post("/refresh", response_model=schemas.TokenResponse)
async def refresh(payload: schemas.RefreshRequest):
	try:
		tokens = await service.refresh_tokens(payload.refresh_token)
	except ValueError as exc:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))
	return tokens


resource_router = APIRouter(prefix="/resources")


@resource_router.get("", response_model=schemas.ResourceListResponse)
async def list_my_resources(
    limit: int = 10,
    offset: int = 0,
    current_user: User = Depends(get_current_user)
):
    total, items = await service.list_available_resources(current_user, limit, offset)
    return schemas.ResourceListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[schemas.ResourceResponse(**item.__dict__) for item in items]
    )


@resource_router.get("/{resource_id}/items", response_model=schemas.ResourceItemListResponse)
async def list_resource_items(
    resource_id: int,
    limit: int = 10,
    offset: int = 0,
    current_user: User = Depends(get_current_user)
):
    try:
        has_perm = await service.check_permission(current_user, resource_id, PermissionActions.READ)
    except ValueError as e:
        if str(e) == "resource_not_found":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="resource_not_found")
        raise e
    
    if not has_perm:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")

    total, items = service.generate_mock_items(resource_id, limit, offset)
    return schemas.ResourceItemListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[schemas.ResourceItem(**item) for item in items]
    )


@resource_router.get("/{resource_id}/items/{item_id}", response_model=schemas.ResourceItem)
async def get_resource_item(
    resource_id: int,
    item_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        has_perm = await service.check_permission(current_user, resource_id, PermissionActions.READ)
    except ValueError as e:
        if str(e) == "resource_not_found":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="resource_not_found")
        raise e
        
    if not has_perm:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")

    item = service.get_mock_item(resource_id, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="item_not_found")
    
    return schemas.ResourceItem(**item)


@resource_router.post("/{resource_id}/items", status_code=status.HTTP_201_CREATED)
async def create_resource_item(
    resource_id: int,
    payload: schemas.ResourceItemCreate,
    current_user: User = Depends(get_current_user)
):
    try:
        has_perm = await service.check_permission(current_user, resource_id, PermissionActions.WRITE)
    except ValueError as e:
        if str(e) == "resource_not_found":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="resource_not_found")
        raise e
        
    if not has_perm:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")

    # Mock creation - do nothing but return success
    return {"status": "created", "id": 101, "name": payload.name}


@resource_router.delete("/{resource_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resource_item(
    resource_id: int,
    item_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        has_perm = await service.check_permission(current_user, resource_id, PermissionActions.DELETE)
    except ValueError as e:
        if str(e) == "resource_not_found":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="resource_not_found")
        raise e
        
    if not has_perm:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")

    # Mock deletion - do nothing
    return None


@resource_router.get("/{resource_id}", response_model=schemas.ResourceResponse)
async def get_resource_details(
    resource_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        # Check if resource exists
        resource = await service.get_resource(resource_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not_found")

    # Determine permissions
    if not getattr(current_user, "role", None):
        await current_user.fetch_related("role")
    
    actions = 0
    if current_user.role.name == service.SUPER_ADMIN_ROLE:
        actions = PermissionActions.READ | PermissionActions.WRITE | PermissionActions.DELETE
    else:
        perm = await Permission.get_or_none(role=current_user.role, resource=resource)
        if perm:
            actions = perm.actions
    
    if not (actions & PermissionActions.READ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")
        
    return schemas.ResourceResponse(
        id=resource.id,
        name=resource.name,
        description=resource.description,
        created_at=resource.created_at,
        updated_at=resource.updated_at,
        user_actions=actions
    )


@resource_router.put("/{resource_id}/items/{item_id}", response_model=schemas.ResourceItem)
async def update_resource_item(
    resource_id: int,
    item_id: int,
    payload: schemas.ResourceItemCreate,
    current_user: User = Depends(get_current_user)
):
    try:
        has_perm = await service.check_permission(current_user, resource_id, PermissionActions.WRITE)
    except ValueError as e:
        if str(e) == "resource_not_found":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="resource_not_found")
        raise e
        
    if not has_perm:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")

    # Mock update
    return {
        "id": item_id,
        "name": payload.name,
        "value": payload.value,
        "resource_id": resource_id,
        "extra_info": f"Updated info {item_id}"
    }
