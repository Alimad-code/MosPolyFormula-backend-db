from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.car import Car


def get_all(db: Session) -> list[Car]:
    return list(db.scalars(select(Car)))


def get_by_id(db: Session, car_id: int) -> Car | None:
    return db.scalar(select(Car).where(Car.id == car_id))


def create(db: Session, car: Car) -> Car:
    db.add(car)
    db.commit()
    db.refresh(car)
    return car


def update(db: Session, car: Car) -> Car:
    db.commit()
    db.refresh(car)
    return car


def delete(db: Session, car: Car) -> None:
    db.delete(car)
    db.commit()
