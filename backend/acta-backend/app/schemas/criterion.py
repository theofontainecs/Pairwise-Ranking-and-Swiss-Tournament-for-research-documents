from pydantic import BaseModel, ConfigDict
from typing import Optional


class Criterion(BaseModel):
    """
    Model for storing scores.
    """
    id: int
    alias: str
    name: str
    prompt_system: str
    prompt_user: str

    model_config = ConfigDict(from_attributes=True)


class CriterionShort(BaseModel):
    """
    Model for storing a short version of the criterion.
    """
    alias: str
    name: str

    model_config = ConfigDict(from_attributes=True)


class CriterionCreate(BaseModel):
    """
    Model for creating a new criterion.
    """
    alias: str
    name: str
    prompt_system: str
    prompt_user: str

    model_config = ConfigDict(from_attributes=True)


class CriterionUpdate(BaseModel):
    """
    Model for updating an existing criterion.
    """
    alias: Optional[str] = None
    name: Optional[str] = None
    prompt_system: Optional[str] = None
    prompt_user: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
