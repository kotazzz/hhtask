from fastapi import APIRouter, HTTPException, status

from app import schemas, service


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
