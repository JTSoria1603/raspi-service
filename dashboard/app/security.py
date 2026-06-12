import secrets

from fastapi import Header, HTTPException, status

from app.config import DASHBOARD_API_TOKEN


def require_api_token(authorization: str = Header(default="")):
    if not DASHBOARD_API_TOKEN:
        return

    scheme, _, token = authorization.partition(" ")
    is_bearer = scheme.lower() == "bearer"
    is_valid = token and secrets.compare_digest(token, DASHBOARD_API_TOKEN)
    if not is_bearer or not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API token",
            headers={"WWW-Authenticate": "Bearer"},
        )
