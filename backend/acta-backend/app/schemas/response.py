from typing import TypeVar, Generic

from pydantic import BaseModel

DataType = TypeVar("DataType")


class Pagination(BaseModel):
    """
    Model for pagination metadata.
    """
    total: int
    current: int


class ResponseList(BaseModel, Generic[DataType]):
    data: list[DataType]
    pagination: Pagination
