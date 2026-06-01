from decimal import Decimal

from pydantic import BaseModel, Field


class PilotCreate(BaseModel):
    name: str
    skill_level: int = Field(ge=1, le=100)
    cost: Decimal = Field(max_digits=12, decimal_places=2)


class PilotRead(BaseModel):
    id: int
    name: str
    skill_level: int
    cost: Decimal

    model_config = {"from_attributes": True}


class PilotUpdate(BaseModel):
    name: str | None = None
    skill_level: int | None = Field(default=None, ge=1, le=100)
    cost: Decimal | None = Field(default=None, max_digits=12, decimal_places=2)
