from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    team_id: Mapped[int] = mapped_column(Integer, ForeignKey("teams.id"), nullable=False)
    pilot_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("pilots.id"), nullable=True)

    team = relationship("Team", back_populates="cars")
    pilot = relationship("Pilot", back_populates="cars")
