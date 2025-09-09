from typing import Literal
from pydantic import BaseModel


class WhenFilter(BaseModel):
    type: Literal["year"]
    value: list[int]


class WhereFilter(BaseModel):
    type: Literal["nbhd"]
    value: Literal["all"]


class Payload(BaseModel):
    group: Literal["milan"]
    indicators: list[str]
    when: WhenFilter
    where: WhereFilter
