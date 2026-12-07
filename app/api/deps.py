from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_token
from app.crud import user as crud_user
from app.db.session import get_db as get_database_session
from app.models.user import User

security = HTTPBearer(auto_error=False)


async def get_db() -> AsyncSession:
    async for session in get_database_session():
        yield session


async def get_current_user_email(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[str]:
    """Get current user email from JWT token."""
    if credentials is None:
        return None
    
    token = credentials.credentials
    email = verify_token(token)
    
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return email


async def get_current_user_optional(
    db: AsyncSession = Depends(get_db),
    current_user_email: Optional[str] = Depends(get_current_user_email),
) -> Optional[User]:
    """Get current user from DB if authenticated, otherwise None."""
    if current_user_email is None:
        return None

    user = await crud_user.get_by_email(db, email=current_user_email)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def get_current_active_user(
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> User:
    """Get current active user."""
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    return current_user
