import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.store import Store
from app.models.product import Product
from app.schemas.schemas import StoreResponse, ProductResponse, ProductCreateRequest, ProductLookupResponse
from app.core.config import settings
import httpx
import json

router = APIRouter(prefix="/merchant", tags=["Merchant"])


async def _call_gemini_barcode_lookup(barcode: str) -> dict:
    """Call Gemini Flash API to look up product details by barcode."""
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your-gemini-api-key":
        return {}

    system_prompt = (
        "You are the Scan N Go Barcode Lookup Assistant. Given a barcode, identify the product's details.\n"
        "If you recognize the barcode, return details about the product. If not, try to infer the product from the barcode prefix (e.g. 890 is India, etc.) or typical products. If you cannot recognize it at all, return empty strings for name and category, but do your absolute best to guess/lookup.\n"
        "You MUST respond ONLY with a JSON object matching this schema:\n"
        "{\n"
        "  \"product_name\": \"Name of product\",\n"
        "  \"category\": \"Category e.g. Dairy, Beverages, Snacks, Personal Care, Bakery\",\n"
        "  \"brand\": \"Brand name (optional, or null)\",\n"
        "  \"description\": \"Brief description (optional, or null)\",\n"
        "  \"price\": typical_price_in_inr_as_float,\n"
        "  \"mrp\": typical_mrp_in_inr_as_float\n"
        "}"
    )

    models = ["gemini-2.5-flash", "gemini-2.0-flash"]
    for model in models:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                gen_config = {
                    "maxOutputTokens": 1000,
                    "temperature": 0.3,
                    "responseMimeType": "application/json"
                }
                if "2.5" in model:
                    gen_config["thinkingConfig"] = {"thinkingBudget": 0}

                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                    f"?key={settings.GEMINI_API_KEY}",
                    json={
                        "system_instruction": {"parts": [{"text": system_prompt}]},
                        "contents": [{"role": "user", "parts": [{"text": f"Barcode: {barcode}"}]}],
                        "generationConfig": gen_config,
                    },
                )
                data = response.json()
                if response.status_code != 200:
                    error_msg = data.get("error", {}).get("message", "Unknown error")
                    print(f"⚠️ Gemini API model {model} returned {response.status_code}: {error_msg}. Trying next.")
                    continue

                text_response = data["candidates"][0]["content"]["parts"][0]["text"]
                text = text_response.strip()

                # Robust json markdown block cleaning
                if text.startswith("```"):
                    first_nl = text.find("\n")
                    if first_nl != -1:
                        text = text[first_nl:].strip()
                    if text.endswith("```"):
                        text = text[:-3].strip()

                return json.loads(text)
        except Exception as e:
            print(f"⚠️ Gemini API request failed for {model}: {e}. Trying next.")
            continue

    return {}



async def require_merchant(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "store_owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Merchant credentials required.",
        )
    return current_user


@router.get("/store", response_model=StoreResponse)
async def get_merchant_store(
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found for this merchant.")
    return StoreResponse(
        id=store.id,
        store_name=store.store_name,
        address=store.address,
        city=store.city,
        latitude=float(store.latitude),
        longitude=float(store.longitude),
        opening_time=str(store.opening_time),
        closing_time=str(store.closing_time),
        store_image=store.store_image,
        status=store.status,
    )


@router.get("/products", response_model=list[ProductResponse])
async def get_merchant_products(
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store first
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found for this merchant.")

    # Get products
    prod_result = await db.execute(
        select(Product).where(Product.store_id == store.id, Product.is_active == True)
    )
    return prod_result.scalars().all()


@router.get("/products/lookup/{barcode}", response_model=ProductLookupResponse)
async def lookup_merchant_product(
    barcode: str,
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Perform a local DB check first (searching all stores for any matching active product).
    result = await db.execute(
        select(Product)
        .where(Product.barcode == barcode, Product.is_active == True)
        .order_by(Product.created_at.desc())
    )
    product = result.scalars().first()

    # If not found and barcode is 12 or 13 digits, try matching by the 12-digit prefix
    if not product and len(barcode) >= 12 and barcode.isdigit():
        prefix = barcode[:12]
        result = await db.execute(
            select(Product)
            .where(Product.barcode.like(f"{prefix}%"), Product.is_active == True)
            .order_by(Product.created_at.desc())
        )
        product = result.scalars().first()

    if product:
        return ProductLookupResponse(
            product_name=product.product_name,
            category=product.category,
            brand=product.brand,
            description=product.description,
            price=float(product.price),
            mrp=float(product.mrp),
        )

    # Fallback to Gemini AI lookup
    ai_data = await _call_gemini_barcode_lookup(barcode)
    
    return ProductLookupResponse(
        product_name=ai_data.get("product_name", ""),
        category=ai_data.get("category", ""),
        brand=ai_data.get("brand"),
        description=ai_data.get("description"),
        price=ai_data.get("price"),
        mrp=ai_data.get("mrp"),
    )


@router.post("/products", response_model=ProductResponse, status_code=201)
async def add_merchant_product(
    payload: ProductCreateRequest,
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found for this merchant.")

    # Check duplicate barcode in this store
    dup = await db.execute(
        select(Product).where(
            Product.barcode == payload.barcode,
            Product.store_id == store.id,
        )
    )
    if dup.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail=f"Product with barcode '{payload.barcode}' already exists in your store.",
        )

    product = Product(
        id=uuid.uuid4(),
        barcode=payload.barcode,
        product_name=payload.product_name,
        category=payload.category,
        brand=payload.brand,
        description=payload.description,
        price=payload.price,
        mrp=payload.mrp,
        stock_quantity=payload.stock_quantity,
        gst_percentage=payload.gst_percentage,
        store_id=store.id,
        is_active=True,
    )
    db.add(product)
    await db.flush()
    await db.commit()
    return product


@router.put("/products/{product_id}/stock")
async def update_merchant_stock(
    product_id: str,
    quantity: int = Query(..., ge=0),
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found.")

    result = await db.execute(
        select(Product).where(Product.id == uuid.UUID(product_id), Product.store_id == store.id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found in your store.")

    product.stock_quantity = quantity
    await db.flush()
    await db.commit()
    return {"product_id": product_id, "new_stock": quantity}


@router.delete("/products/{product_id}")
async def delete_merchant_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
    merchant: User = Depends(require_merchant),
):
    # Get store
    store_result = await db.execute(select(Store).where(Store.owner_id == merchant.id))
    store = store_result.scalar_one_or_none()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found.")

    result = await db.execute(
        select(Product).where(Product.id == uuid.UUID(product_id), Product.store_id == store.id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found in your store.")

    product.is_active = False
    await db.flush()
    await db.commit()
    return {"message": "Product deleted successfully.", "product_id": product_id}
