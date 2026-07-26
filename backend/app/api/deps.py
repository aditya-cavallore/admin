from bson import ObjectId
from bson.errors import InvalidId
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.core.database import get_database
from app.core.security import decode_access_token
from app.models.common import serialize_doc
from app.models.user import UserPublic, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

_credentials_exc = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_current_user(token: str = Depends(oauth2_scheme)) -> UserPublic:
    payload = decode_access_token(token)
    if payload is None or "sub" not in payload:
        raise _credentials_exc

    try:
        oid = ObjectId(payload["sub"])
    except InvalidId:
        raise _credentials_exc

    db = get_database()
    doc = await db.users.find_one({"_id": oid})
    if doc is None:
        raise _credentials_exc

    user = serialize_doc(doc)
    if not user.get("is_active", True):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")

    user.pop("hashed_password", None)
    return UserPublic(**user)


def require_roles(*roles: UserRole):
    async def _checker(current: UserPublic = Depends(get_current_user)) -> UserPublic:
        if current.role not in roles and current.role != UserRole.admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current

    return _checker
