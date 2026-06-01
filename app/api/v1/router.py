from fastapi import APIRouter

from app.api.v1 import cars, pilots, teams

router = APIRouter(prefix="/api/v1")
router.include_router(teams.router)
router.include_router(pilots.router)
router.include_router(cars.router)
