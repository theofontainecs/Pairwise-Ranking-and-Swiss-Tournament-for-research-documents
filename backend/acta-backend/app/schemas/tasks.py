from pydantic import BaseModel, ConfigDict


class TournamentTaskCreate(BaseModel):
    """
    Model for creating a new tournament task.
    """
    name: str
    criterion_id: int

    model_config = ConfigDict(from_attributes=True)


class TestTaskCreate(BaseModel):
    """
    Model for creating a new tournament task.
    """
    name: str
    test_id: int

    model_config = ConfigDict(from_attributes=True)
