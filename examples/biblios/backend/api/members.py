from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from application.services import MemberService
from application.dtos import (
    MemberDto, CreateMemberDto, UpdateMemberDto, MemberSearchDto, PayFineDto
)
from pydomain.ddd.application import PagedResultDto

from main import get_session

router = APIRouter()


@router.post("/", response_model=MemberDto, status_code=status.HTTP_201_CREATED)
async def register_member(
    dto: CreateMemberDto,
    session: AsyncSession = Depends(get_session)
):
    """Register a new library member"""
    service = MemberService(session)
    try:
        return await service.register_member(dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{member_id}", response_model=MemberDto)
async def update_member(
    member_id: str,
    dto: UpdateMemberDto,
    session: AsyncSession = Depends(get_session)
):
    """Update member information"""
    service = MemberService(session)
    try:
        return await service.update_member(member_id, dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{member_id}", response_model=MemberDto)
async def get_member(
    member_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Get member by ID"""
    service = MemberService(session)
    try:
        return await service.get_member(member_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/search", response_model=PagedResultDto[MemberDto])
async def search_members(
    dto: MemberSearchDto,
    session: AsyncSession = Depends(get_session)
):
    """Search members with filters"""
    service = MemberService(session)
    return await service.search_members(dto)


@router.post("/{member_id}/suspend", status_code=status.HTTP_204_NO_CONTENT)
async def suspend_member(
    member_id: str,
    reason: str,
    session: AsyncSession = Depends(get_session)
):
    """Suspend a member account"""
    service = MemberService(session)
    try:
        await service.suspend_member(member_id, reason)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{member_id}/activate", status_code=status.HTTP_204_NO_CONTENT)
async def activate_member(
    member_id: str,
    session: AsyncSession = Depends(get_session)
):
    """Activate a suspended member account"""
    service = MemberService(session)
    try:
        await service.activate_member(member_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/fines/pay", status_code=status.HTTP_204_NO_CONTENT)
async def pay_fine(
    dto: PayFineDto,
    session: AsyncSession = Depends(get_session)
):
    """Record fine payment"""
    service = MemberService(session)
    try:
        await service.pay_fine(dto)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/email/{email}", response_model=MemberDto)
async def get_member_by_email(
    email: str,
    session: AsyncSession = Depends(get_session)
):
    """Get member by email address"""
    service = MemberService(session)
    search_dto = MemberSearchDto(email=email, max_result_count=1)
    result = await service.search_members(search_dto)
    if not result.items:
        raise HTTPException(status_code=404, detail="Member not found")
    return result.items[0]


@router.get("/membership/{membership_number}", response_model=MemberDto)
async def get_member_by_membership_number(
    membership_number: str,
    session: AsyncSession = Depends(get_session)
):
    """Get member by membership number"""
    service = MemberService(session)
    search_dto = MemberSearchDto(membership_number=membership_number, max_result_count=1)
    result = await service.search_members(search_dto)
    if not result.items:
        raise HTTPException(status_code=404, detail="Member not found")
    return result.items[0]