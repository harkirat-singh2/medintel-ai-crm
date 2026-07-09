from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.repositories.user_repository import UserRepository
from app.models.user import User
from app.schemas.auth import UserRegister, UserLogin, Token
from app.core import security


class AuthService:
    def __init__(self, db_session: AsyncSession):
        self.user_repo = UserRepository(db_session)

    async def register_user(self, user_in: UserRegister) -> User:
        # Check if username exists
        existing_username = await self.user_repo.get_by_username(user_in.username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered",
            )

        # Check if email exists
        existing_email = await self.user_repo.get_by_email(user_in.email)
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        hashed_password = security.get_password_hash(user_in.password)
        new_user = User(
            username=user_in.username,
            email=user_in.email,
            hashed_password=hashed_password,
        )
        return await self.user_repo.create(new_user)

    async def authenticate_user(self, credentials: UserLogin) -> Token:
        user = await self.user_repo.get_by_username(credentials.username)
        if not user or not security.verify_password(
            credentials.password, user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = security.create_access_token(subject=user.username)
        return Token(access_token=access_token, token_type="bearer")

    async def get_user_by_username(self, username: str) -> Optional[User]:
        return await self.user_repo.get_by_username(username)
