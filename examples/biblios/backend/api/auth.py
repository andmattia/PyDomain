from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from database import get_session

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: LoginRequest,
    session: AsyncSession = Depends(get_session)
):
    """Login with username and password"""
    # For demo purposes, accept any login
    # In production, validate against database

    if credentials.username == "admin@biblios.com":
        # Librarian role
        return TokenResponse(
            access_token="demo-token-librarian",
            expires_in=3600,
            refresh_token="demo-refresh-token"
        )
    elif credentials.username in ["john.doe@example.com", "jane.smith@example.com"]:
        # Member role
        return TokenResponse(
            access_token="demo-token-member",
            expires_in=3600,
            refresh_token="demo-refresh-token"
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )


@router.post("/token", response_model=TokenResponse)
async def token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session)
):
    """OAuth2 compatible token endpoint"""
    credentials = LoginRequest(username=form_data.username, password=form_data.password)
    return await login(credentials, session)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    session: AsyncSession = Depends(get_session)
):
    """Refresh access token using refresh token"""
    # For demo purposes, always return a new token
    # In production, validate the refresh token

    return TokenResponse(
        access_token="demo-token-refreshed",
        expires_in=3600,
        refresh_token="demo-refresh-token-new"
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(token: str = Depends(oauth2_scheme)):
    """Logout and invalidate token"""
    # In production, add token to blacklist or remove from active sessions
    return


@router.get("/me")
async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Get current user information"""
    # For demo purposes, return mock user data
    # In production, decode JWT and fetch user from database

    if token == "demo-token-librarian":
        return {
            "id": "admin-001",
            "email": "admin@biblios.com",
            "first_name": "Admin",
            "last_name": "User",
            "roles": ["Librarian", "Admin"],
            "permissions": [
                "Books.View", "Books.Create", "Books.Update", "Books.Delete",
                "Members.View", "Members.Create", "Members.Update", "Members.Delete",
                "Circulation.Checkout", "Circulation.Return", "Circulation.Renew",
                "Circulation.ManageFines"
            ]
        }
    else:
        return {
            "id": "member-001",
            "email": "john.doe@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "roles": ["Member"],
            "permissions": [
                "Books.View",
                "Circulation.ViewLoans"
            ]
        }