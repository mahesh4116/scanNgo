from pydantic import BaseModel, EmailStr, Field
import uuid
from datetime import datetime


# ── Auth ──────────────────────────────────────────────────────────────────────
class SignupRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str = Field(..., pattern=r"^\+?[0-9]{10,15}$")
    password: str = Field(..., min_length=8)
    role: str = "customer"
    store_name: str | None = None
    address: str | None = None
    city: str | None = None
    pincode: str | None = None


class LoginRequest(BaseModel):
    phone: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: str
    full_name: str
    role: str


class RefreshRequest(BaseModel):
    refresh_token: str


# ── User ──────────────────────────────────────────────────────────────────────
class UserResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str
    phone: str
    profile_image: str | None
    loyalty_points: int
    wallet_balance: float
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdateRequest(BaseModel):
    full_name: str | None = None
    phone: str | None = None


# ── Store ─────────────────────────────────────────────────────────────────────
class StoreResponse(BaseModel):
    id: uuid.UUID
    store_name: str
    address: str
    city: str
    latitude: float
    longitude: float
    opening_time: str
    closing_time: str
    store_image: str | None
    status: str
    distance_km: float | None = None

    class Config:
        from_attributes = True


class StoreCreateRequest(BaseModel):
    store_name: str = Field(..., min_length=2, max_length=200)
    address: str
    city: str
    pincode: str = Field(..., min_length=6, max_length=10)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    opening_time: str = Field(..., description="HH:MM format e.g. 09:00")
    closing_time: str = Field(..., description="HH:MM format e.g. 22:00")
    phone: str | None = None


# ── Product ───────────────────────────────────────────────────────────────────
class ProductResponse(BaseModel):
    id: uuid.UUID
    barcode: str
    product_name: str
    category: str
    brand: str | None
    description: str | None
    price: float
    mrp: float
    stock_quantity: int
    product_image: str | None
    gst_percentage: float
    store_id: uuid.UUID

    class Config:
        from_attributes = True


class ProductCreateRequest(BaseModel):
    barcode: str = Field(..., min_length=3, max_length=50)
    product_name: str = Field(..., min_length=2, max_length=200)
    category: str = Field(..., min_length=2, max_length=100)
    brand: str | None = None
    description: str | None = None
    price: float = Field(..., gt=0)
    mrp: float = Field(..., gt=0)
    stock_quantity: int = Field(0, ge=0)
    gst_percentage: float = Field(18.0, ge=0, le=100)
    store_id: uuid.UUID | None = None


# ── Cart ──────────────────────────────────────────────────────────────────────
class CartItemResponse(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    product_image: str | None
    quantity: int
    unit_price: float
    total_price: float

    class Config:
        from_attributes = True


class AddToCartRequest(BaseModel):
    product_id: uuid.UUID
    store_id: uuid.UUID
    quantity: int = Field(1, ge=1)


class UpdateCartRequest(BaseModel):
    quantity: int = Field(..., ge=0)


class CartSummaryResponse(BaseModel):
    items: list[CartItemResponse]
    subtotal: float
    gst_total: float
    discount: float
    final_total: float
    item_count: int


# ── Order ─────────────────────────────────────────────────────────────────────
class PlaceOrderRequest(BaseModel):
    store_id: uuid.UUID
    payment_method: str = Field(..., pattern="^(upi|wallet|card|cash)$")
    payment_reference: str | None = None
    loyalty_points_to_redeem: int = 0


class OrderItemResponse(BaseModel):
    product_name: str
    barcode: str
    quantity: int
    unit_price: float
    line_total: float

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: uuid.UUID
    order_number: str
    store_id: uuid.UUID
    subtotal: float
    gst_amount: float
    discount_amount: float
    order_total: float
    payment_status: str
    payment_method: str | None
    order_status: str
    qr_code: str | None
    items: list[OrderItemResponse]
    loyalty_points_earned: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── QR ────────────────────────────────────────────────────────────────────────
class QRValidateRequest(BaseModel):
    token: str
    gate_device_id: str | None = None


class QRValidateResponse(BaseModel):
    valid: bool
    order_id: str | None
    message: str


# ── AI ────────────────────────────────────────────────────────────────────────
class AiChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str | None = None


class AiChatResponse(BaseModel):
    response: str
    session_id: str
    intent: str | None


# ── Loyalty ───────────────────────────────────────────────────────────────────
class LoyaltyTransactionResponse(BaseModel):
    id: uuid.UUID
    transaction_type: str
    points: int
    balance_after: int
    description: str
    created_at: datetime
    order_id: uuid.UUID | None

    class Config:
        from_attributes = True


# ── Fraud ─────────────────────────────────────────────────────────────────────
class FraudReportRequest(BaseModel):
    event_type: str = Field(
        ...,
        pattern="^(rapid_scan|duplicate_qr|cart_mismatch|abnormal_qty|suspicious_ip)$",
    )
    risk_score: int = Field(..., ge=0, le=100)
    detail: dict
    device_id: str | None = None


class FraudScoreResponse(BaseModel):
    user_id: uuid.UUID
    risk_score: int
    risk_level: str  # clean | low | medium | high | critical
    message: str


class FraudEventResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID | None
    event_type: str
    risk_score: int
    activity_log: str
    ip_address: str | None
    device_id: str | None
    resolved: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ── AI Recipe Planner DTOs ───────────────────────────────────────────────────
class RecipePlanRequest(BaseModel):
    recipe_query: str = Field(..., min_length=2, max_length=200)
    store_id: str


class RecipeIngredientItem(BaseModel):
    name: str
    quantity: str
    available: bool
    product_id: uuid.UUID | None = None
    product_name: str | None = None
    price: float | None = None
    image: str | None = None
    barcode: str | None = None


class RecipePlanResponse(BaseModel):
    recipe_name: str
    description: str
    prep_time: str
    cook_time: str
    instructions: list[str]
    ingredients: list[RecipeIngredientItem]


class ProductLookupResponse(BaseModel):
    product_name: str
    category: str
    brand: str | None = None
    description: str | None = None
    price: float | None = None
    mrp: float | None = None

