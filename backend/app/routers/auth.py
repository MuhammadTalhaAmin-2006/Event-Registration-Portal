import os
import re
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from jwt.exceptions import InvalidTokenError

from app.database import get_db
from app.models.user import User
from app.security import encrypt_phone, decrypt_phone

load_dotenv()

router = APIRouter()

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 20
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=1, max_length=72)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=72)
    new_password: str = Field(min_length=8, max_length=72)


class PhoneRequest(BaseModel):
    phone: str = Field(
        min_length=7,
        max_length=20,
        pattern=r"^\+?[0-9]+$"
    )


def create_access_token(user):
    if not JWT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="JWT_SECRET is not configured"
        )

    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRE_MINUTES)
    }

    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(data: RegisterRequest, db: Session = Depends(get_db)):
    email = data.email.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid email address"
        )

    if not data.username.strip():
        raise HTTPException(
            status_code=400,
            detail="Username cannot be empty"
        )

    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="An account with this email already exists"
        )

    password_hash = bcrypt.hashpw(
        data.password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    new_user = User(
        username=data.username.strip(),
        email=email,
        hashed_password=password_hash,
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email,
            "role": new_user.role,
            "created_at": new_user.created_at
        }
    }


@router.post("/login")
def login_user(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    email = data.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if user is None or not bcrypt.checkpw(
        data.password.encode("utf-8"),
        user.hashed_password.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(user)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=JWT_EXPIRE_MINUTES * 60,
        path="/"
    )

    return {
        "message": "Login successful",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role
        }
    }


@router.post("/logout")
def logout_user(response: Response):
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        path="/"
    )
    return {"message": "Logged out successfully"}


def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("access_token")

    if not JWT_SECRET:
        raise HTTPException(
            status_code=500,
            detail="JWT_SECRET is not configured"
        )

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM]
        )
        user_id = int(payload.get("sub"))
    except (InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user


def get_admin_user(
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return current_user


@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role
    }


@router.get("/admin")
def admin_dashboard(
    admin: User = Depends(get_admin_user)
):
    return {
        "message": "Welcome to the admin dashboard",
        "admin": admin.username
    }


@router.put("/change-password")
def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_password_bytes = data.current_password.encode("utf-8")
    new_password_bytes = data.new_password.encode("utf-8")

    # bcrypt only accepts passwords up to 72 bytes.
    if len(current_password_bytes) > 72 or len(new_password_bytes) > 72:
        raise HTTPException(
            status_code=400,
            detail="Passwords must be no longer than 72 UTF-8 bytes"
        )

    if not bcrypt.checkpw(
        current_password_bytes,
        current_user.hashed_password.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    if data.current_password == data.new_password:
        raise HTTPException(
            status_code=400,
            detail="New password must be different from your current password"
        )

    current_user.hashed_password = bcrypt.hashpw(
        new_password_bytes,
        bcrypt.gensalt()
    ).decode("utf-8")

    db.commit()
    db.refresh(current_user)

    return {"message": "Password changed successfully"}


@router.put("/phone")
def update_phone(
    data: PhoneRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_user.phone_encrypted = encrypt_phone(data.phone)
    db.commit()
    db.refresh(current_user)
    return {"message": "Phone number encrypted and saved successfully"}


@router.get("/phone")
def get_phone(
    current_user: User = Depends(get_current_user)
):
    phone = None
    if current_user.phone_encrypted:
        phone = decrypt_phone(current_user.phone_encrypted)
    return {"phone": phone}
