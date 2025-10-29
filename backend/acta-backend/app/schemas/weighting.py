from pydantic import BaseModel, PositiveInt, StringConstraints, conint, conlist, field_validator
from typing import List, Annotated


class Weight(BaseModel):
    criterion_id: conint(gt=0)
    weight: PositiveInt


class Weighting(BaseModel):
    id: conint(gt=0)
    name: Annotated[str, StringConstraints(min_length=1, max_length=100)]
    weights: List[Weight]


class WeightingCreate(BaseModel):
    name: Annotated[str, StringConstraints(min_length=1, max_length=100)]
    weights: conlist(Weight, min_length=1)

    @field_validator('weights')
    @classmethod
    def validate_no_duplicate_criteria(cls, v):
        criterion_ids = [weight.criterion_id for weight in v]
        if len(criterion_ids) != len(set(criterion_ids)):
            raise ValueError("Duplicate criterion_id found in weights")
        return v


class WeightingUpdate(BaseModel):
    name: Annotated[str, StringConstraints(min_length=1, max_length=100)] | None = None
    weights: conlist(Weight, min_length=1) | None = None

    @field_validator('weights')
    @classmethod
    def validate_no_duplicate_criteria(cls, v):
        criterion_ids = [weight.criterion_id for weight in v]
        if len(criterion_ids) != len(set(criterion_ids)):
            raise ValueError("Duplicate criterion_id found in weights")
        return v
