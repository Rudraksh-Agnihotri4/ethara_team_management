from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, SignupRequest, TokenResponse


class AuthService:
    @staticmethod
    def signup(db: Session, payload: SignupRequest) -> TokenResponse:
        existing_user = UserRepository.get_by_email(db, payload.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered",
            )

        role = "admin" if UserRepository.count_users(db) == 0 else "member"
        user = UserRepository.create_user(
            db=db,
            name=payload.name,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role=role,
        )
        token = create_access_token(subject=str(user.id), extra={"role": user.role})
        return TokenResponse(access_token=token, user=user)

    @staticmethod
    def login(db: Session, payload: LoginRequest) -> TokenResponse:
        user = UserRepository.get_by_email(db, payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        token = create_access_token(subject=str(user.id), extra={"role": user.role})
        return TokenResponse(access_token=token, user=user)

