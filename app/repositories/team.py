from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.team import Team


def get_all(db: Session) -> list[Team]:
    return list(db.scalars(select(Team)))


def get_by_id(db: Session, team_id: int) -> Team | None:
    return db.scalar(select(Team).where(Team.id == team_id))


def create(db: Session, team: Team) -> Team:
    db.add(team)
    db.commit()
    db.refresh(team)
    return team


def update(db: Session, team: Team) -> Team:
    db.commit()
    db.refresh(team)
    return team


def delete(db: Session, team: Team) -> None:
    db.delete(team)
    db.commit()
