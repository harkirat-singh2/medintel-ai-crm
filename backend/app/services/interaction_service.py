from typing import List, Optional, Tuple, Dict, Any
import uuid
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.repositories.interaction_repository import InteractionRepository
from app.repositories.hcp_repository import HCPRepository
from app.models.interaction import Interaction, InteractionProduct, InteractionTopic, InteractionFollowUp
from app.schemas.interaction import InteractionCreate


class InteractionService:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.interaction_repo = InteractionRepository(db_session)
        self.hcp_repo = HCPRepository(db_session)

    async def log_interaction(
        self, user_id: uuid.UUID, interaction_in: InteractionCreate
    ) -> Interaction:
        try:
            # 1. Verify HCP exists and belongs to the authenticated user.
            hcp = await self.hcp_repo.get_by_id_and_user(user_id, interaction_in.hcp_id)
            if not hcp:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="HCP not found",
                )

            # 2. Convert samples_distributed and materials_shared to JSON-compatible dicts if present.
            samples = None
            if interaction_in.samples_distributed:
                samples = [s.model_dump() for s in interaction_in.samples_distributed]

            materials = None
            if interaction_in.materials_shared:
                materials = [m.model_dump() for m in interaction_in.materials_shared]

            # 3. Create core interaction.
            interaction = Interaction(
                user_id=user_id,
                hcp_id=interaction_in.hcp_id,
                date=interaction_in.date,
                time=interaction_in.time,
                sentiment=interaction_in.sentiment,
                samples_distributed=samples,
                materials_shared=materials,
                outcomes=interaction_in.outcomes,
                notes=interaction_in.notes,
            )

            # 4. Add products.
            for p_name in interaction_in.products_discussed:
                interaction.products.append(
                    InteractionProduct(product=p_name)
                )

            # 5. Add topics.
            for t_name in interaction_in.topics_discussed:
                interaction.topics.append(
                    InteractionTopic(topic=t_name)
                )

            # 6. Add follow ups.
            for fu in interaction_in.follow_ups:
                interaction.follow_ups.append(
                    InteractionFollowUp(
                        task=fu.task,
                        due_date=fu.due_date,
                        completed=fu.completed,
                    )
                )

            # 7. Write to db.
            db_interaction = await self.interaction_repo.create(interaction)

            # Load relationships with the same user scope used by reads.
            return await self.interaction_repo.get_by_id_with_details_for_user(
                db_interaction.id,
                user_id,
            )
        except HTTPException:
            await self.db_session.rollback()
            raise
        except SQLAlchemyError as exc:
            await self.db_session.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save interaction due to a database error.",
            ) from exc
        except Exception as exc:
            await self.db_session.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save interaction.",
            ) from exc

    async def get_interaction_details(
        self,
        user_id: uuid.UUID,
        interaction_id: uuid.UUID,
    ) -> Optional[Interaction]:
        interaction = await self.interaction_repo.get_by_id_with_details_for_user(
            interaction_id,
            user_id,
        )
        if not interaction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Interaction not found",
            )
        return interaction

    async def list_user_interactions(
        self, user_id: uuid.UUID, skip: int = 0, limit: int = 100
    ) -> Tuple[List[Interaction], int]:
        return await self.interaction_repo.get_by_user_with_details(
            user_id=user_id, skip=skip, limit=limit
        )

    async def get_dashboard_stats(self, user_id: uuid.UUID) -> Dict[str, Any]:
        return await self.interaction_repo.get_stats_for_user(user_id)

    async def search_interactions(
        self, user_id: uuid.UUID, query: str, skip: int = 0, limit: int = 20
    ) -> Tuple[List[Interaction], int]:
        return await self.interaction_repo.search_for_user(user_id, query, skip=skip, limit=limit)

    async def list_hcp_interactions(
        self, user_id: uuid.UUID, hcp_id: uuid.UUID, skip: int = 0, limit: int = 20
    ) -> Tuple[List[Interaction], int]:
        return await self.interaction_repo.get_by_hcp_for_user(
            user_id=user_id, hcp_id=hcp_id, skip=skip, limit=limit
        )
