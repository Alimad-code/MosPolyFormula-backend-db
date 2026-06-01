from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.car import Car
from app.repositories import car as repo
from app.schemas.car import CarCreate, CarRead, CarUpdate

router = APIRouter(prefix="/cars", tags=["cars"])


@router.get("/", response_model=list[CarRead])
def list_cars(db: Session = Depends(get_db)):
    return repo.get_all(db)


@router.get("/{car_id}", response_model=CarRead)
def get_car(car_id: int, db: Session = Depends(get_db)):
    car = repo.get_by_id(db, car_id)
    if car is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Машина не найдена.", "details": {"id": car_id}},
        )
    return car


@router.post("/", response_model=CarRead, status_code=201)
def create_car(data: CarCreate, db: Session = Depends(get_db)):
    car = Car(**data.model_dump())
    return repo.create(db, car)


@router.put("/{car_id}", response_model=CarRead)
def update_car(car_id: int, data: CarUpdate, db: Session = Depends(get_db)):
    car = repo.get_by_id(db, car_id)
    if car is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Машина не найдена.", "details": {"id": car_id}},
        )
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(car, field, value)
    return repo.update(db, car)


@router.delete("/{car_id}", status_code=204)
def delete_car(car_id: int, db: Session = Depends(get_db)):
    car = repo.get_by_id(db, car_id)
    if car is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "NOT_FOUND", "message": "Машина не найдена.", "details": {"id": car_id}},
        )
    repo.delete(db, car)
