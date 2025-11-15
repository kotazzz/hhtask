from fastapi import APIRouter, Depends, HTTPException, Header, status

from app import schemas, service
from app.security import decode_token, is_token_version_valid
from app.models import User


router = APIRouter(prefix="/auth")


async def get_current_user(authorization: str = Header(...)) -> User:
	if not authorization.startswith("Bearer "):
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid_token")
	token = authorization.split(" ", 1)[1]
	try:
		decoded = decode_token(token)
	except Exception:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid_token")
	if decoded.get("type") != "access":
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid_token")
	user_id = int(decoded.get("sub", 0))
	user = await User.get_or_none(id=user_id)
	if not user or not user.is_active:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid_token")
	if not is_token_version_valid(decoded, user.token_version):
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid_token")
	return user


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
