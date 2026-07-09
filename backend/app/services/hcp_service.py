from typing import List, Optional, Tuple
import uuid
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.repositories.hcp_repository import HCPRepository
from app.models.hcp import HCP
from app.schemas.hcp import HCPCreate


class HCPService:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.hcp_repo = HCPRepository(db_session)

    async def create_hcp(self, user_id: uuid.UUID, hcp_in: HCPCreate) -> HCP:
        # Check if email is already registered
        try:
            # Check if email is already registered only when email is provided.
            if hcp_in.email:
                existing_hcp = await self.hcp_repo.get_by_email(user_id, hcp_in.email)
                if existing_hcp:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="An HCP with this email is already registered",
                    )

            new_hcp = HCP(
                user_id=user_id,
                name=hcp_in.name,
                specialty=hcp_in.specialty,
                email=hcp_in.email,
                phone=hcp_in.phone,
                hospital=hcp_in.hospital,
            )
            return await self.hcp_repo.create(new_hcp)
        except IntegrityError as exc:
            await self.db_session.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to create HCP due to a database constraint violation.",
            ) from exc
        except HTTPException:
            await self.db_session.rollback()
            raise
        except Exception as exc:
            await self.db_session.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create HCP.",
            ) from exc

    async def get_hcp(self, user_id: uuid.UUID, hcp_id) -> Optional[HCP]:
        hcp = await self.hcp_repo.get_by_id_and_user(user_id, hcp_id)
        if not hcp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Healthcare Professional not found",
            )
        return hcp

    async def get_hcps(
        self,
        user_id: uuid.UUID,
        search_query: Optional[str] = None,
        specialty: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[HCP], int]:
        return await self.hcp_repo.search_and_filter(
            user_id=user_id,
            search_query=search_query,
            specialty=specialty,
            skip=skip,
            limit=limit,
        )
