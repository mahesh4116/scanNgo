import json
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.product import Product
from app.schemas.schemas import ProductResponse
from app.core.redis_client import cache_product_scan, get_cached_product

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/scan/{barcode}", response_model=ProductResponse)
async def scan_barcode(
    barcode: str,
    store_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Ultra-fast barcode scan lookup.
    1. Check Redis cache first (sub-1ms)
    2. Fall back to indexed PostgreSQL query
    3. Cache result in Redis for 30 minutes
    """
    # 1. Redis cache hit
    cached = await get_cached_product(f"{barcode}:{store_id}")
    if cached:
        return json.loads(cached)

    # 2. DB lookup — uses idx_products_barcode index
    result = await db.execute(
        select(Product).where(
            Product.barcode == barcode,
            Product.store_id == uuid.UUID(store_id),
            Product.is_active == True,
        )
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found in this store")

    # 3. Cache for 30 minutes
    product_dict = {
        "id": str(product.id),
        "barcode": product.barcode,
        "product_name": product.product_name,
        "category": product.category,
        "brand": product.brand,
        "description": product.description,
        "price": float(product.price),
        "mrp": float(product.mrp),
        "stock_quantity": product.stock_quantity,
        "product_image": product.product_image,
        "gst_percentage": float(product.gst_percentage),
        "store_id": str(product.store_id),
    }
    await cache_product_scan(f"{barcode}:{store_id}", json.dumps(product_dict))
    return product_dict


@router.get("/", response_model=list[ProductResponse])
async def list_products(
    store_id: str = Query(...),
    category: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Product).where(
        Product.store_id == uuid.UUID(store_id),
        Product.is_active == True,
    )
    if category:
        query = query.where(Product.category == category)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Product).where(Product.id == uuid.UUID(product_id)))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
