from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.team import Team
from app.repositories import team as repo
from app.schemas.team import TeamCreate, TeamRead, TeamUpdate

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("/", response_model=list[TeamRead])
def list_teams(db: Session = Depends(get_db)):
    return repo.get_all(db)


@router.get("/{team_id}", response_model=TeamRead)
def get_team(team_id: int, db: Session = Depends(get_db)):
    team = repo.get_by_id(db, team_id)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Команда не найдена.", "details": {"id": team_id}},
        )
    return team


@router.post("/", response_model=TeamRead, status_code=201)
def create_team(data: TeamCreate, db: Session = Depends(get_db)):
    team = Team(**data.model_dump())
    return repo.create(db, team)


@router.put("/{team_id}", response_model=TeamRead)
def update_team(team_id: int, data: TeamUpdate, db: Session = Depends(get_db)):
    team = repo.get_by_id(db, team_id)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Команда не найдена.", "details": {"id": team_id}},
        )
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(team, field, value)
    return repo.update(db, team)


@router.delete("/{team_id}", status_code=204)
def delete_team(team_id: int, db: Session = Depends(get_db)):
    team = repo.get_by_id(db, team_id)
    if team is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Команда не найдена.", "details": {"id": team_id}},
        )
    repo.delete(db, team)
