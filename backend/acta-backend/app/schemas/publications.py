from pydantic import BaseModel, ConfigDict


class Publication(BaseModel):
    """
    Model for storing publication metadata.
    """

    id: int
    original_id: str
    title: str | None
    year: int | None
    description: str | None
    organisms: list[str] | None
    publisher: str | None
    authors: list[str] | None

    model_config = ConfigDict(from_attributes=True)
