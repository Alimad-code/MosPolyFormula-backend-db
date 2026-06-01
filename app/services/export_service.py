import json
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.car import Car
from app.models.pilot import Pilot
from app.models.team import Team

EXPORT_DIR = Path("json")


def _ensure_dir():
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def export_all(db: Session) -> str:
    _ensure_dir()

    teams = db.query(Team).all()
    pilots = db.query(Pilot).all()
    cars = db.query(Car).all()

    data = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "teams": [{"id": t.id, "name": t.name, "budget": str(t.budget)} for t in teams],
        "pilots": [{"id": p.id, "name": p.name, "skill_level": p.skill_level, "cost": str(p.cost)} for p in pilots],
        "cars": [
            {"team_id": c.team_id, "pilot_id": c.pilot_id} for c in cars
        ],
    }

    filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = EXPORT_DIR / filename
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return filename


def list_exports() -> list[dict]:
    _ensure_dir()
    result = []
    for f in sorted(EXPORT_DIR.glob("*.json"), reverse=True):
        stat = f.stat()
        result.append({
            "filename": f.name,
            "size": stat.st_size,
            "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
        })
    return result


def read_export(filename: str) -> dict | None:
    filepath = EXPORT_DIR / filename
    if not filepath.exists():
        return None
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def import_from_json(db: Session, data: dict) -> dict:
    created = {"teams": 0, "pilots": 0, "cars": 0}
    updated = {"teams": 0, "pilots": 0}

    team_id_map = {}
    for t_data in data.get("teams", []):
        existing = db.query(Team).filter(Team.name == t_data["name"]).first()
        if existing:
            existing.budget = t_data["budget"]
            updated["teams"] += 1
        else:
            existing = Team(name=t_data["name"], budget=t_data["budget"])
            db.add(existing)
            db.flush()
            created["teams"] += 1
        team_id_map[t_data["id"]] = existing.id

    pilot_id_map = {}
    for p_data in data.get("pilots", []):
        existing = db.query(Pilot).filter(Pilot.name == p_data["name"]).first()
        if existing:
            existing.skill_level = p_data["skill_level"]
            existing.cost = p_data["cost"]
            updated["pilots"] += 1
        else:
            existing = Pilot(
                name=p_data["name"],
                skill_level=p_data["skill_level"],
                cost=p_data["cost"],
            )
            db.add(existing)
            db.flush()
            created["pilots"] += 1
        pilot_id_map[p_data["id"]] = existing.id

    db.flush()

    existing_cars = list(db.query(Car).all())
    used_pilots = {c.pilot_id for c in existing_cars if c.pilot_id is not None}
    team_car_counts: dict[int, int] = {}
    for c in existing_cars:
        team_car_counts[c.team_id] = team_car_counts.get(c.team_id, 0) + 1

    for c_data in data.get("cars", []):
        new_team_id = team_id_map.get(c_data["team_id"])
        new_pilot_id = pilot_id_map.get(c_data["pilot_id"]) if c_data.get("pilot_id") else None
        if new_team_id is None:
            continue
        if team_car_counts.get(new_team_id, 0) >= 2:
            continue
        if new_pilot_id is not None and new_pilot_id in used_pilots:
            continue
        car = Car(team_id=new_team_id, pilot_id=new_pilot_id)
        db.add(car)
        team_car_counts[new_team_id] = team_car_counts.get(new_team_id, 0) + 1
        if new_pilot_id is not None:
            used_pilots.add(new_pilot_id)
        created["cars"] += 1

    db.commit()
    return {"created": created, "updated": updated}


def import_from_file(db: Session, filename: str) -> dict | None:
    data = read_export(filename)
    if data is None:
        return None
    return import_from_json(db, data)
