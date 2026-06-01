from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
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
    team_cars = db.scalars(select(Car).where(Car.team_id == data.team_id)).all()
    if len(team_cars) >= 2:
        raise HTTPException(
            status_code=400,
            detail={"code": "LIMIT_EXCEEDED", "message": "В команде не может быть больше двух машин."},
        )

    if data.pilot_id is not None:
        pilot_car = db.scalar(select(Car).where(Car.pilot_id == data.pilot_id))
        if pilot_car is not None:
            raise HTTPException(
                status_code=400,
                detail={"code": "DUPLICATE", "message": "Этот пилот уже назначен на другую машину."},
            )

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

    new_team_id = data.team_id if data.team_id is not None else car.team_id
    new_pilot_id = data.pilot_id if data.pilot_id is not None else car.pilot_id

    if data.team_id is not None and data.team_id != car.team_id:
        team_cars = db.scalars(select(Car).where(Car.team_id == new_team_id)).all()
        if len(team_cars) >= 2:
            raise HTTPException(
                status_code=400,
                detail={"code": "LIMIT_EXCEEDED", "message": "В команде не может быть больше двух машин."},
            )

    if data.pilot_id is not None and data.pilot_id != car.pilot_id:
        pilot_car = db.scalar(select(Car).where(Car.pilot_id == new_pilot_id))
        if pilot_car is not None:
            raise HTTPException(
                status_code=400,
                detail={"code": "DUPLICATE", "message": "Этот пилот уже назначен на другую машину."},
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
