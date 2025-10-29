from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Literal, Optional

from database import get_database
import app.crud.tags as crud
from app.schemas.tags import ParamType

router = APIRouter(
    prefix="/api/tags",
    tags=["tags"],
    responses={404: {"description": "Not found"}},
)

@router.get("")
async def get_tags(type: Optional[ParamType]=None, db: AsyncSession = Depends(get_database)):
    return await crud.get_tags(type, db)

@router.get("/organisms")
async def get_organisms_list(db: AsyncSession = Depends(get_database)):
    return await crud.get_organisms(db)