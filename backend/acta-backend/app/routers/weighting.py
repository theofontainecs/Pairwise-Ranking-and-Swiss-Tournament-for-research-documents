from fastapi import APIRouter, Depends, HTTPException
from pydantic import conint
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from database import get_database
from database.models import Criterion
from app.schemas.weighting import Weighting, WeightingCreate, WeightingUpdate
from app.crud.weighting import (
    get_weighting,
    get_weightings,
    create_weighting,
    patch_weighting,
    delete_weighting,
)

router = APIRouter(prefix="/api/weightings", tags=["weightings"])


@router.get("", response_model=list[Weighting])
async def list_weightings(
        offset: conint(ge=0) = 0, limit: conint(gt=0, le=100) = 50, db: AsyncSession = Depends(get_database)
):
    return await get_weightings(offset=offset, limit=limit, session=db)


@router.get("/{weighting_id}", response_model=Weighting)
async def retrieve_weighting(weighting_id: int, db: AsyncSession = Depends(get_database)):
    weighting = await get_weighting(weighting_id=weighting_id, session=db)
    if not weighting:
        raise HTTPException(status_code=404, detail="Weighting not found")
    return weighting


@router.post("", response_model=Weighting, status_code=201)
async def create_new_weighting(
        data: WeightingCreate, db: AsyncSession = Depends(get_database)
):
    # validate the input data (check foreign keys)
    for weight in data.weights or []:  # handle case where weights might be None
        if not (await db.execute(
                select(text("1")).where(Criterion.id == weight.criterion_id)
        )).scalar():
            raise HTTPException(
                status_code=422,
                detail=f"Criterion with id {weight.criterion_id} does not exist"
            )

    return await create_weighting(data=data, session=db)


@router.patch("/{weighting_id}", response_model=Weighting)
async def partially_update_weighting(
        weighting_id: int, data: WeightingUpdate, db: AsyncSession = Depends(get_database)
):
    for weight in data.weights or []:  # handle case where weights might be None
        if not (await db.execute(
                select(text("1")).where(Criterion.id == weight.criterion_id)
        )).scalar():
            raise HTTPException(
                status_code=422,
                detail=f"Criterion with id {weight.criterion_id} does not exist"
            )

    updated_weighting = await patch_weighting(
        weighting_id=weighting_id, data=data, session=db
    )
    if not updated_weighting:
        raise HTTPException(status_code=404, detail="Weighting not found")
    return updated_weighting


@router.delete("/{weighting_id}", status_code=204)
async def remove_weighting(weighting_id: int, db: AsyncSession = Depends(get_database)):
    success = await delete_weighting(weighting_id=weighting_id, session=db)
    print(success)
    if not success:
        raise HTTPException(status_code=404, detail="Weighting not found")
