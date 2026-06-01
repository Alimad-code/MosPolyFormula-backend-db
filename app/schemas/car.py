from pydantic import BaseModel


class CarCreate(BaseModel):
    name: str
    team_id: int
    pilot_id: int | None = None


class CarRead(BaseModel):
    id: int
    name: str
    team_id: int
    pilot_id: int | None

    model_config = {"from_attributes": True}


class CarUpdate(BaseModel):
    name: str | None = None
    team_id: int | None = None
    pilot_id: int | None = None
