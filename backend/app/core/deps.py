from beanie import PydanticObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError

from app.core.security import decode_access_token
from app.models.user import User

# HTTPBearer expects "Authorization: Bearer <token>" — same header format as the Node version
bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> User:
    """
    Dependency that protects a route: verifies the JWT and loads the user
    fresh from the DB (not just trusting the token payload), so a deleted
    user is rejected even with a still-valid token.
    """
    token = credentials.credentials

    try:
        user_id = decode_access_token(token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authorized, invalid or expired token",
        )

    try:
        user = await User.get(PydanticObjectId(user_id))
    except Exception:
        user = None

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists",
        )

    return user
