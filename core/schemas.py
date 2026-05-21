import typing
from enum import Enum

from pydantic import BaseModel


class ClientType(str, Enum):
    httpx = "httpx"
    requests = "requests"


class ItemBaseSchema(BaseModel):
    name: str
    number: typing.Optional[int]
    is_valid: typing.Optional[bool]


class ItemSchema(ItemBaseSchema):
    id: int
    is_valid: bool


class ItemDetailedBaseSchema(ItemBaseSchema):
    description: typing.Optional[str] = None
    tags: list[str] = []
    external_id: typing.Optional[str] = None


class ItemDetailedSchema(ItemSchema):
    description: typing.Optional[str] = None
    tags: list[str] = []
    external_id: typing.Optional[str] = None
