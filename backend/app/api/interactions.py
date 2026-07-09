from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from typing import Any, Dict

from app.api.deps import get_db, get_current_user
from app.schemas.interaction import InteractionCreate, InteractionDisplay, InteractionListResponse
from app.services.interaction_service import InteractionService
from app.models.user import User

router = APIRouter(prefix="/interactions", tags=["Interactions"])


@router.post("/", response_model=InteractionDisplay, status_code=status.HTTP_201_CREATED)
async def log_interaction(
    interaction_in: InteractionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    interaction_service = InteractionService(db)
    return await interaction_service.log_interaction(current_user.id, interaction_in)


@router.get("/stats", response_model=Dict[str, Any])
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    interaction_service = InteractionService(db)
    return await interaction_service.get_dashboard_stats(current_user.id)


@router.get("/search", response_model=InteractionListResponse)
async def search_interactions(
    q: str = Query(..., min_length=1, description="Search query"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    interaction_service = InteractionService(db)
    items, total = await interaction_service.search_interactions(
        current_user.id, q, skip=skip, limit=limit
    )
    return InteractionListResponse(total=total, items=items)


@router.get("/", response_model=InteractionListResponse)
async def list_interactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    interaction_service = InteractionService(db)
    items, total = await interaction_service.list_user_interactions(
        current_user.id, skip=skip, limit=limit
    )
    return InteractionListResponse(total=total, items=items)


@router.get("/{interaction_id}", response_model=InteractionDisplay)
async def get_interaction(
    interaction_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    interaction_service = InteractionService(db)
    return await interaction_service.get_interaction_details(current_user.id, interaction_id)
