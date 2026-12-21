import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import DBSettings
from models import User
from response_models import UserRead
from security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme)) -> UserRead:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Недействительные учетные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        subject = payload.get("sub")
        if not isinstance(subject, str) or not subject.isdigit():
            raise credentials_exception
    except jwt.InvalidTokenError:
        raise credentials_exception

    user_id = int(subject)
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.id == user_id).first()
        if user is None or not user.is_active:
            raise credentials_exception
        return UserRead(id=user.id, name=user.name, role_id=user.role_id)