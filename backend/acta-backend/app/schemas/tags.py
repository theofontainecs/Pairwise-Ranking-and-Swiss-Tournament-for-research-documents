from pydantic import BaseModel
from enum import Enum

class ParamType(str, Enum):
    theme = "theme"
    organisms = "organisms"
    region = "region"


class Tag(BaseModel):
    """
    Model for storing a tag.
    """
    id: int
    type: ParamType
    name: str