"""Authentication endpoints: register, login, refresh, logout, profile."""

from __future__ import annotations

import secrets
import uuid

import httpx
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserProfileResponse,
)
from app.schemas.common import MessageResponse
from app.services.audit import log_audit_event


router = APIRouter(prefix="/auth", tags=["Authentication"])


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("/register", response_model=UserProfileResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)) -> User:
    normalized_email = payload.email.lower().strip()
    existing = db.execute(select(User).where(User.email == normalized_email)).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=normalized_email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        preferred_language=payload.preferred_language,
    )
    db.add(user)
    db.flush()

    log_audit_event(
        db,
        action="auth.register",
        user_id=user.id,
        resource_type="user",
        resource_id=str(user.id),
        ip_address=_client_ip(request),
    )
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    normalized_email = payload.email.lower().strip()
    user = db.execute(select(User).where(User.email == normalized_email)).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.hashed_password):
        log_audit_event(
            db,
            action="auth.login_failed",
            user_id=user.id if user else None,
            ip_address=_client_ip(request),
            status="failure",
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled.",
        )

    access_token, expires_at = create_access_token(str(user.id), user.token_version)
    refresh_token, _ = create_refresh_token(str(user.id), user.token_version)

    log_audit_event(
        db,
        action="auth.login",
        user_id=user.id,
        resource_type="user",
        resource_id=str(user.id),
        ip_address=_client_ip(request),
    )
    db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_at=expires_at,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_tokens(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        decoded = decode_token(payload.refresh_token, expected_type="refresh")
        user_id = uuid.UUID(decoded["sub"])
        token_ver = int(decoded.get("ver", -1))
    except (jwt.PyJWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )

    user = db.get(User, user_id)
    if user is None or not user.is_active or user.token_version != token_ver:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is no longer valid.",
        )

    access_token, expires_at = create_access_token(str(user.id), user.token_version)
    new_refresh, _ = create_refresh_token(str(user.id), user.token_version)
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh,
        expires_at=expires_at,
    )


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    # Increment token_version so all existing access & refresh tokens are immediately invalidated.
    current_user.token_version += 1
    log_audit_event(
        db,
        action="auth.logout",
        user_id=current_user.id,
        resource_type="user",
        resource_id=str(current_user.id),
        ip_address=_client_ip(request),
    )
    db.commit()
    return MessageResponse(message="Logged out successfully.")


class GoogleAuthRequest(BaseModel):
    id_token: str


@router.post("/google", response_model=TokenResponse)
def google_sign_in(
    payload: GoogleAuthRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Verify a Google Identity Services ID token and issue MediLens JWT tokens."""
    settings = get_settings()
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google Sign-In is not configured on the server. Set GOOGLE_CLIENT_ID in .env.local.",
        )

    try:
        resp = httpx.get(
            "https://oauth2.googleapis.com/tokeninfo",
            params={"id_token": payload.id_token},
            timeout=10.0,
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to reach Google token verification service.",
        )

    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google ID token.",
        )

    info = resp.json()
    if info.get("aud") != settings.GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google token audience mismatch.",
        )
    if str(info.get("email_verified")).lower() != "true":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google account email is not verified.",
        )

    email = (info.get("email") or "").lower().strip()
    if not email:
        raise HTTPException(status_code=400, detail="Google token did not include an email.")

    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None:
        full_name = (info.get("name") or email.split("@")[0]).strip()[:150]
        user = User(
            email=email,
            full_name=full_name,
            hashed_password=hash_password(secrets.token_urlsafe(32)),
            preferred_language="en",
        )
        db.add(user)
        db.flush()

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled.")

    access_token, expires_at = create_access_token(str(user.id), user.token_version)
    refresh_token, _ = create_refresh_token(str(user.id), user.token_version)
    log_audit_event(
        db,
        action="auth.google_login",
        user_id=user.id,
        resource_type="user",
        resource_id=str(user.id),
        ip_address=_client_ip(request),
    )
    db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_at=expires_at,
    )


class FirebaseAuthRequest(BaseModel):
    id_token: str


@router.post("/firebase", response_model=TokenResponse)
def firebase_sign_in(
    payload: FirebaseAuthRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Verify a Firebase Auth ID token (e.g., Sign in with Google) and issue MediLens JWT tokens."""
    settings = get_settings()
    if not settings.FIREBASE_WEB_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase Auth is not configured on the server. Set FIREBASE_WEB_API_KEY.",
        )

    try:
        resp = httpx.post(
            "https://identitytoolkit.googleapis.com/v1/accounts:lookup",
            headers={"X-Goog-Api-Key": settings.FIREBASE_WEB_API_KEY},
            json={"idToken": payload.id_token},
            timeout=10.0,
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to reach Firebase token verification service.",
        )

    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Firebase ID token.",
        )

    users = resp.json().get("users") or []
    if not users:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Firebase user not found.")

    fb_user = users[0]
    if not fb_user.get("emailVerified"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Google account email is not verified.")

    email = (fb_user.get("email") or "").lower().strip()
    if not email:
        raise HTTPException(status_code=400, detail="Firebase token did not include an email.")

    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None:
        full_name = (fb_user.get("displayName") or email.split("@")[0]).strip()[:150]
        user = User(
            email=email,
            full_name=full_name,
            hashed_password=hash_password(secrets.token_urlsafe(32)),
            preferred_language="en",
        )
        db.add(user)
        db.flush()

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled.")

    access_token, expires_at = create_access_token(str(user.id), user.token_version)
    refresh_token, _ = create_refresh_token(str(user.id), user.token_version)
    log_audit_event(
        db,
        action="auth.firebase_google_login",
        user_id=user.id,
        resource_type="user",
        resource_id=str(user.id),
        ip_address=_client_ip(request),
    )
    db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_at=expires_at,
    )


@router.get("/profile", response_model=UserProfileResponse)
def get_profile(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.delete("/account", response_model=MessageResponse)
def delete_account(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Delete the current user's account and cascade-delete all associated records."""
    from app.services.storage import PrivateLocalStorage

    storage = PrivateLocalStorage()
    doc_paths = [d.stored_path for d in current_user.documents]
    uid = current_user.id

    log_audit_event(
        db,
        action="auth.account_deleted",
        user_id=None,
        resource_type="user",
        resource_id=str(uid),
        ip_address=_client_ip(request),
    )
    db.delete(current_user)
    db.commit()

    for rel_path in doc_paths:
        storage.delete_file(rel_path)

    return MessageResponse(message="Account and associated medical records deleted.")
