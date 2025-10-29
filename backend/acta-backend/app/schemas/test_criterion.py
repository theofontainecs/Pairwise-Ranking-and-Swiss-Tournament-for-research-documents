from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class TestCriterion(BaseModel):
    """
    Model for storing test criteria.
    """
    id: int
    criterion_id: int
    name: str
    prompt_system: str
    prompt_user: str
    creation_date: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TestCriterionCreate(BaseModel):
    """
    Model for creating a new test criterion.
    """
    criterion_id: int
    name: str
    prompt_system: str
    prompt_user: str

    model_config = ConfigDict(from_attributes=True)


class TestCriterionUpdate(BaseModel):
    """
    Model for updating an existing test criterion.
    """
    criterion_id: Optional[int] = None
    name: Optional[str] = None
    prompt_system: Optional[str] = None
    prompt_user: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
