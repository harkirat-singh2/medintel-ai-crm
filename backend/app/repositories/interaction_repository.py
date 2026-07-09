from typing import List, Optional, Tuple, Dict, Any
import uuid
from datetime import date
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.interaction import Interaction, InteractionProduct, InteractionFollowUp
from app.repositories.base import BaseRepository


class InteractionRepository(BaseRepository[Interaction]):
    def __init__(self, db_session: AsyncSession):
        super().__init__(Interaction, db_session)

    async def get_by_id_with_details(self, id: uuid.UUID) -> Optional[Interaction]:
        query = (
            select(self.model)
            .options(
                selectinload(self.model.products),
                selectinload(self.model.topics),
                selectinload(self.model.follow_ups),
                selectinload(self.model.hcp),
                selectinload(self.model.user),
            )
            .where(self.model.id == id)
        )
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_id_with_details_for_user(
        self,
        interaction_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Optional[Interaction]:
        query = (
            select(self.model)
            .options(
                selectinload(self.model.products),
                selectinload(self.model.topics),
                selectinload(self.model.follow_ups),
                selectinload(self.model.hcp),
                selectinload(self.model.user),
            )
            .where(
                self.model.id == interaction_id,
                self.model.user_id == user_id,
            )
        )
        result = await self.db_session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_user_with_details(
        self,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[Interaction], int]:
        count_stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        count_result = await self.db_session.execute(count_stmt)
        total = count_result.scalar_one()

        select_stmt = (
            select(self.model)
            .options(
                selectinload(self.model.products),
                selectinload(self.model.topics),
                selectinload(self.model.follow_ups),
                selectinload(self.model.hcp),
            )
            .where(self.model.user_id == user_id)
            .order_by(self.model.date.desc(), self.model.time.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db_session.execute(select_stmt)
        items = list(result.scalars().all())

        return items, total

    async def get_stats_for_user(self, user_id: uuid.UUID) -> Dict[str, Any]:
        """Aggregate dashboard statistics scoped to the authenticated user."""
        total_stmt = select(func.count(self.model.id)).where(self.model.user_id == user_id)
        total_result = await self.db_session.execute(total_stmt)
        total_interactions = total_result.scalar_one()

        today = date.today()
        today_stmt = select(func.count(self.model.id)).where(
            self.model.user_id == user_id,
            self.model.date == today,
        )
        today_result = await self.db_session.execute(today_stmt)
        today_count = today_result.scalar_one()

        # Sentiment breakdown
        sentiment_stmt = (
            select(self.model.sentiment, func.count(self.model.id))
            .where(self.model.user_id == user_id, self.model.sentiment.isnot(None))
            .group_by(self.model.sentiment)
        )
        sentiment_result = await self.db_session.execute(sentiment_stmt)
        sentiment_breakdown = {row[0]: row[1] for row in sentiment_result.all()}

        # Top products (most discussed)
        products_stmt = (
            select(InteractionProduct.product, func.count(InteractionProduct.product))
            .join(self.model, InteractionProduct.interaction_id == self.model.id)
            .where(self.model.user_id == user_id)
            .group_by(InteractionProduct.product)
            .order_by(func.count(InteractionProduct.product).desc())
            .limit(5)
        )
        products_result = await self.db_session.execute(products_stmt)
        top_products = [{"product": row[0], "count": row[1]} for row in products_result.all()]

        # Pending follow-ups
        pending_stmt = (
            select(InteractionFollowUp, self.model)
            .join(self.model, InteractionFollowUp.interaction_id == self.model.id)
            .where(
                self.model.user_id == user_id,
                InteractionFollowUp.completed == False,  # noqa: E712
            )
            .options(selectinload(InteractionFollowUp.interaction))
            .order_by(InteractionFollowUp.due_date.asc().nullslast())
            .limit(10)
        )
        pending_result = await self.db_session.execute(pending_stmt)
        pending_rows = pending_result.all()
        pending_follow_ups = [
            {
                "id": str(row[0].id),
                "task": row[0].task,
                "due_date": str(row[0].due_date) if row[0].due_date else None,
                "interaction_id": str(row[0].interaction_id),
                "hcp_id": str(row[1].hcp_id),
                "interaction_date": str(row[1].date),
            }
            for row in pending_rows
        ]

        # Monthly activity (last 6 months)
        month_expr = func.date_trunc("month", self.model.date).label("month")
        monthly_stmt = (
            select(month_expr, func.count(self.model.id).label("count"))
            .where(self.model.user_id == user_id)
            .group_by(month_expr)
            .order_by(month_expr.desc())
            .limit(6)
        )
        monthly_result = await self.db_session.execute(monthly_stmt)
        monthly_activity = [
            {"month": str(row[0])[:7], "count": row[1]}
            for row in monthly_result.all()
        ]

        return {
            "total_interactions": total_interactions,
            "today_count": today_count,
            "sentiment_breakdown": sentiment_breakdown,
            "top_products": top_products,
            "pending_follow_ups": pending_follow_ups,
            "monthly_activity": monthly_activity,
        }

    async def search_for_user(
        self,
        user_id: uuid.UUID,
        query: str,
        skip: int = 0,
        limit: int = 20,
    ) -> Tuple[List[Interaction], int]:
        """Full-text search across interactions scoped to the authenticated user."""
        pattern = f"%{query.lower()}%"

        product_match = (
            select(InteractionProduct.interaction_id)
            .where(func.lower(InteractionProduct.product).like(pattern))
            .scalar_subquery()
        )

        filters = or_(
            func.lower(self.model.sentiment).like(pattern),
            func.lower(self.model.notes).like(pattern),
            func.lower(self.model.outcomes).like(pattern),
            self.model.id.in_(product_match),
        )

        count_stmt = (
            select(func.count(self.model.id))
            .where(self.model.user_id == user_id, filters)
        )
        count_result = await self.db_session.execute(count_stmt)
        total = count_result.scalar_one()

        select_stmt = (
            select(self.model)
            .options(
                selectinload(self.model.products),
                selectinload(self.model.topics),
                selectinload(self.model.follow_ups),
                selectinload(self.model.hcp),
            )
            .where(self.model.user_id == user_id, filters)
            .order_by(self.model.date.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db_session.execute(select_stmt)
        return list(result.scalars().all()), total

    async def get_by_hcp_for_user(
        self,
        user_id: uuid.UUID,
        hcp_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> Tuple[List[Interaction], int]:
        count_stmt = select(func.count(self.model.id)).where(
            self.model.user_id == user_id,
            self.model.hcp_id == hcp_id,
        )
        count_result = await self.db_session.execute(count_stmt)
        total = count_result.scalar_one()

        select_stmt = (
            select(self.model)
            .options(
                selectinload(self.model.products),
                selectinload(self.model.topics),
                selectinload(self.model.follow_ups),
                selectinload(self.model.hcp),
            )
            .where(self.model.user_id == user_id, self.model.hcp_id == hcp_id)
            .order_by(self.model.date.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db_session.execute(select_stmt)
        return list(result.scalars().all()), total
