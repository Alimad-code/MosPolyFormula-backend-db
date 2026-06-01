import json

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services import export_service

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/")
def export_data(db: Session = Depends(get_db)):
    filename = export_service.export_all(db)
    return {"filename": filename, "message": "Экспорт выполнен."}


@router.get("/files")
def list_exports():
    return export_service.list_exports()


@router.post("/import")
def import_data(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail={"code": "BAD_REQUEST", "message": "Ожидается JSON-файл."})

    content = file.file.read()
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail={"code": "BAD_REQUEST", "message": "Некорректный JSON."})

    result = export_service.import_from_json(db, data)
    return result


@router.delete("/files/{filename}")
def delete_export(filename: str):
    filepath = export_service.EXPORT_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Файл не найден."})
    filepath.unlink()
    return {"message": "Файл удалён."}


@router.post("/import/{filename}")
def import_from_file(filename: str, db: Session = Depends(get_db)):
    result = export_service.import_from_file(db, filename)
    if result is None:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Файл не найден."})
    return result
