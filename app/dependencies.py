from fastapi import Depends, Header, HTTPException, status

from app.models import User
from app.security import decode_token, is_token_version_valid
from app.service import SUPER_ADMIN_ROLE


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
	await user.fetch_related("role")
	return user


async def require_super_admin(user: User = Depends(get_current_user)) -> User:
	role = getattr(user, "role", None)
	if role and role.name == SUPER_ADMIN_ROLE:
		return user
	if not role:
		await user.fetch_related("role")
		if user.role.name == SUPER_ADMIN_ROLE:
			return user
	raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")
