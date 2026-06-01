from decimal import Decimal

from pydantic import BaseModel, Field


class TeamCreate(BaseModel):
    name: str
    budget: Decimal = Field(default=0, max_digits=12, decimal_places=2)


class TeamRead(BaseModel):
    id: int
    name: str
    budget: Decimal

    model_config = {"from_attributes": True}


class TeamUpdate(BaseModel):
    name: str | None = None
    budget: Decimal | None = Field(default=None, max_digits=12, decimal_places=2)
