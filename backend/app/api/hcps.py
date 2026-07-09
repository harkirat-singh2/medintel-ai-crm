from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from typing import Optional

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.hcp import HCPCreate, HCPDisplay, HCPListResponse
from app.schemas.interaction import InteractionListResponse
from app.services.hcp_service import HCPService
from app.services.interaction_service import InteractionService

router = APIRouter(prefix="/hcps", tags=["Healthcare Professionals"])


@router.post("/", response_model=HCPDisplay, status_code=status.HTTP_201_CREATED)
async def create_hcp(
    hcp_in: HCPCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hcp_service = HCPService(db)
    return await hcp_service.create_hcp(current_user.id, hcp_in)


@router.get("/", response_model=HCPListResponse)
async def list_hcps(
    search: Optional[str] = Query(None, description="Search by name, specialty, or hospital"),
    specialty: Optional[str] = Query(None, description="Filter by specialty"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hcp_service = HCPService(db)
    items, total = await hcp_service.get_hcps(
        current_user.id,
        search_query=search,
        specialty=specialty,
        skip=skip,
        limit=limit,
    )
    return HCPListResponse(total=total, items=items)


@router.get("/{hcp_id}", response_model=HCPDisplay)
async def get_hcp(
    hcp_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hcp_service = HCPService(db)
    return await hcp_service.get_hcp(current_user.id, hcp_id)


@router.get("/{hcp_id}/interactions", response_model=InteractionListResponse)
async def get_hcp_interactions(
    hcp_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hcp_service = HCPService(db)
    await hcp_service.get_hcp(current_user.id, hcp_id)  # ownership check
    interaction_service = InteractionService(db)
    items, total = await interaction_service.list_hcp_interactions(
        current_user.id, hcp_id, skip=skip, limit=limit
    )
    return InteractionListResponse(total=total, items=items)
