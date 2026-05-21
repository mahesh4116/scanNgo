import math
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.store import Store
from app.schemas.schemas import StoreResponse

router = APIRouter(prefix="/stores", tags=["Stores"])


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two GPS coords in km."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@router.get("/", response_model=list[StoreResponse])
async def list_stores(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Store).where(Store.status == "open"))
    stores = result.scalars().all()
    return [
        StoreResponse(
            **{col: getattr(s, col) for col in ["id","store_name","address","city","latitude",
               "longitude","store_image","status","phone"]},
            opening_time=str(s.opening_time),
            closing_time=str(s.closing_time),
        )
        for s in stores
    ]


@router.get("/nearest", response_model=list[StoreResponse])
async def nearest_stores(
    lat: float = Query(..., description="User latitude"),
    lng: float = Query(..., description="User longitude"),
    radius_km: float = Query(10, description="Search radius in km"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Store).where(Store.status == "open"))
    stores = result.scalars().all()

    nearby = []
    for s in stores:
        dist = _haversine_km(lat, lng, float(s.latitude), float(s.longitude))
        if dist <= radius_km:
            nearby.append(
                StoreResponse(
                    **{col: getattr(s, col) for col in ["id","store_name","address","city",
                       "latitude","longitude","store_image","status"]},
                    opening_time=str(s.opening_time),
                    closing_time=str(s.closing_time),
                    distance_km=round(dist, 2),
                )
            )
    nearby.sort(key=lambda x: x.distance_km or 9999)
    return nearby


@router.get("/nearby", response_model=list[StoreResponse])
async def nearby_stores(
    lat: float = Query(..., description="User latitude"),
    lng: float = Query(..., description="User longitude"),
    radius_km: float = Query(50.0, description="Search radius in km"),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Store).where(Store.status == "open"))
    stores = result.scalars().all()

    nearby = []
    for s in stores:
        dist = _haversine_km(lat, lng, float(s.latitude), float(s.longitude))
        if dist <= radius_km:
            nearby.append(
                StoreResponse(
                    **{col: getattr(s, col) for col in ["id","store_name","address","city",
                       "latitude","longitude","store_image","status"]},
                    opening_time=str(s.opening_time),
                    closing_time=str(s.closing_time),
                    distance_km=round(dist, 2),
                )
            )
    nearby.sort(key=lambda x: x.distance_km or 9999)
    return nearby


@router.get("/{store_id}", response_model=StoreResponse)
async def get_store(store_id: str, db: AsyncSession = Depends(get_db)):
    import uuid
    result = await db.execute(select(Store).where(Store.id == uuid.UUID(store_id)))
    store = result.scalar_one_or_none()
    if not store:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Store not found")
    return StoreResponse(
        **{col: getattr(store, col) for col in ["id","store_name","address","city","latitude",
           "longitude","store_image","status"]},
        opening_time=str(store.opening_time),
        closing_time=str(store.closing_time),
    )
