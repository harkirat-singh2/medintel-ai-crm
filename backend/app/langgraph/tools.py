import uuid
from typing import List, Dict, Any
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interaction import Interaction, InteractionProduct, InteractionTopic, InteractionFollowUp
from app.repositories.hcp_repository import HCPRepository
from app.repositories.interaction_repository import InteractionRepository


async def search_hcp_tool(name: str, user_id: str, db_session: AsyncSession) -> List[Dict[str, Any]]:
    """Search HCP database for doctors matching the name within the authenticated user's tenant."""
    repo = HCPRepository(db_session)
    items, _ = await repo.search_and_filter(user_id=uuid.UUID(user_id), search_query=name, limit=5)
    return [
        {
            "id": str(hcp.id),
            "name": hcp.name,
            "specialty": hcp.specialty,
            "hospital": hcp.hospital,
        }
        for hcp in items
    ]


async def log_interaction_tool(
    user_id: str,
    draft: Dict[str, Any],
    db_session: AsyncSession,
) -> Dict[str, Any]:
    """Commit the staged interaction draft to the PostgreSQL database."""
    try:
        hcp_uuid = uuid.UUID(draft["hcp_id"])
        user_uuid = uuid.UUID(user_id)

        hcp_repo = HCPRepository(db_session)
        owned_hcp = await hcp_repo.get_by_id_and_user(user_uuid, hcp_uuid)
        if not owned_hcp:
            raise ValueError("The selected HCP does not belong to the authenticated user.")

        products = draft.get("products_discussed", [])
        topics = draft.get("topics_discussed", [])

        samples_in = draft.get("samples_distributed", [])
        samples = [{"product": s["product"], "quantity": int(s["quantity"])} for s in samples_in] if samples_in else []

        materials_in = draft.get("materials_shared", [])
        materials = [{"name": m["name"], "url": m.get("url")} for m in materials_in] if materials_in else []

        follow_ups_in = draft.get("follow_ups", [])

        interaction = Interaction(
            user_id=user_uuid,
            hcp_id=hcp_uuid,
            date=draft["date"],
            time=draft.get("time"),
            sentiment=draft.get("sentiment"),
            samples_distributed=samples,
            materials_shared=materials,
            outcomes=draft.get("outcomes"),
            notes=draft.get("notes"),
        )

        for p in products:
            interaction.products.append(InteractionProduct(product=p))

        for t in topics:
            interaction.topics.append(InteractionTopic(topic=t))

        for fu in follow_ups_in:
            interaction.follow_ups.append(
                InteractionFollowUp(
                    task=fu["task"],
                    due_date=fu.get("due_date"),
                    completed=fu.get("completed", False)
                )
            )

        db_session.add(interaction)
        await db_session.flush()

        repo = InteractionRepository(db_session)
        loaded = await repo.get_by_id_with_details_for_user(interaction.id, user_uuid)

        return {
            "interaction_id": str(loaded.id),
            "id": str(loaded.id),
            "hcp_id": str(loaded.hcp_id),
            "hcp_name": draft.get("hcp_name") or loaded.hcp.name,
            "date": loaded.date,
            "time": loaded.time,
            "sentiment": loaded.sentiment,
            "products": [p.product for p in loaded.products],
            "topics": [t.topic for t in loaded.topics],
            "samples": loaded.samples_distributed or [],
            "materials": loaded.materials_shared or [],
            "outcomes": loaded.outcomes,
            "notes": loaded.notes,
            "follow_ups": [
                {
                    "task": fu.task,
                    "due_date": fu.due_date,
                    "completed": fu.completed,
                }
                for fu in loaded.follow_ups
            ],
        }
    except (SQLAlchemyError, ValueError):
        await db_session.rollback()
        raise
    except Exception:
        await db_session.rollback()
        raise


def edit_interaction_tool(
    draft: Dict[str, Any],
    updates: Dict[str, Any],
) -> Dict[str, Any]:
    """Edit fields in the staged draft."""
    updated = draft.copy()
    for k, v in updates.items():
        if v is not None:
            updated[k] = v
    return updated
