from datetime import datetime

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from jwt import PyJWTError
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db
from ..models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")
settings = get_settings()


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except PyJWTError as exc:
        raise credentials_exception from exc

    sub = payload.get("sub")
    if sub is None:
        raise credentials_exception

    user = db.query(User).filter(User.id == int(sub)).first()
    if not user:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")

    user.last_seen_at = datetime.utcnow()
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def require_role(*roles: str):
    def wrapper(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions"
            )
        return current_user

    return wrapper


def get_optional_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User | None:
    """Get current user if authenticated, otherwise return None"""
    try:
        return get_current_user(token, db)
    except HTTPException:
        return None
