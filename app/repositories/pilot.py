from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.pilot import Pilot


def get_all(db: Session) -> list[Pilot]:
    return list(db.scalars(select(Pilot)))


def get_by_id(db: Session, pilot_id: int) -> Pilot | None:
    return db.scalar(select(Pilot).where(Pilot.id == pilot_id))


def create(db: Session, pilot: Pilot) -> Pilot:
    db.add(pilot)
    db.commit()
    db.refresh(pilot)
    return pilot


def update(db: Session, pilot: Pilot) -> Pilot:
    db.commit()
    db.refresh(pilot)
    return pilot


def delete(db: Session, pilot: Pilot) -> None:
    db.delete(pilot)
    db.commit()
