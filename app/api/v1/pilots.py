from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.pilot import Pilot
from app.repositories import pilot as repo
from app.schemas.pilot import PilotCreate, PilotRead, PilotUpdate

router = APIRouter(prefix="/pilots", tags=["pilots"])


@router.get("/", response_model=list[PilotRead])
def list_pilots(db: Session = Depends(get_db)):
    return repo.get_all(db)


@router.get("/{pilot_id}", response_model=PilotRead)
def get_pilot(pilot_id: int, db: Session = Depends(get_db)):
    pilot = repo.get_by_id(db, pilot_id)
    if pilot is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Пилот не найден.", "details": {"id": pilot_id}},
        )
    return pilot


@router.post("/", response_model=PilotRead, status_code=201)
def create_pilot(data: PilotCreate, db: Session = Depends(get_db)):
    pilot = Pilot(**data.model_dump())
    return repo.create(db, pilot)


@router.put("/{pilot_id}", response_model=PilotRead)
def update_pilot(pilot_id: int, data: PilotUpdate, db: Session = Depends(get_db)):
    pilot = repo.get_by_id(db, pilot_id)
    if pilot is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Пилот не найден.", "details": {"id": pilot_id}},
        )
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(pilot, field, value)
    return repo.update(db, pilot)


@router.delete("/{pilot_id}", status_code=204)
def delete_pilot(pilot_id: int, db: Session = Depends(get_db)):
    pilot = repo.get_by_id(db, pilot_id)
    if pilot is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Пилот не найден.", "details": {"id": pilot_id}},
        )
    repo.delete(db, pilot)
