from pydantic import BaseModel


class CarCreate(BaseModel):
    team_id: int
    pilot_id: int | None = None


class CarRead(BaseModel):
    id: int
    team_id: int
    pilot_id: int | None

    model_config = {"from_attributes": True}


class CarUpdate(BaseModel):
    team_id: int | None = None
    pilot_id: int | None = None
