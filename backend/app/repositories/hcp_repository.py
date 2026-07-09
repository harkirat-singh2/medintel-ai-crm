from typing import List, Optional, Tuple
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.hcp import HCP
from app.repositories.base import BaseRepository


class HCPRepository(BaseRepository[HCP]):
    def __init__(self, db_session: AsyncSession):
        super().__init__(HCP, db_session)

    async def get_by_email(self, user_id, email: Optional[str]) -> Optional[HCP]:
        if not email:
            return None
        query = select(self.model).where(
            self.model.user_id == user_id,
            self.model.email == email,
        )
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_id_and_user(self, user_id, hcp_id) -> Optional[HCP]:
        query = select(self.model).where(
            self.model.id == hcp_id,
            self.model.user_id == user_id,
        )
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def search_and_filter(
        self,
        user_id,
        search_query: Optional[str] = None,
        specialty: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[HCP], int]:
        # Count query base
        count_stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        select_stmt = select(self.model).where(self.model.user_id == user_id)

        filters = []
        if specialty:
            filters.append(self.model.specialty == specialty)
        
        if search_query:
            search_pattern = f"%{search_query.lower()}%"
            filters.append(
                or_(
                    func.lower(self.model.name).like(search_pattern),
                    func.lower(self.model.specialty).like(search_pattern),
                    func.lower(self.model.hospital).like(search_pattern),
                )
            )

        if filters:
            count_stmt = count_stmt.where(*filters)
            select_stmt = select_stmt.where(*filters)

        # Execute total count
        count_result = await self.db_session.execute(count_stmt)
        total = count_result.scalar_one()

        # Execute items query
        select_stmt = select_stmt.offset(skip).limit(limit)
        items_result = await self.db_session.execute(select_stmt)
        items = list(items_result.scalars().all())

        return items, total
