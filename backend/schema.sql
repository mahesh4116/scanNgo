-- ============================================================
-- Scan N Go — Complete PostgreSQL Schema
-- Production-ready with indexes, constraints, UUIDs
-- ============================================================

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── USERS ────────────────────────────────────────────────────
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    full_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(255) UNIQUE NOT NULL,
    phone           VARCHAR(20)  UNIQUE NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    profile_image   VARCHAR(500),
    loyalty_points  INTEGER NOT NULL DEFAULT 0,
    wallet_balance  NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_users_email  ON users(email);
CREATE INDEX idx_users_phone  ON users(phone);

-- ── STORES ────────────────────────────────────────────────────
CREATE TABLE stores (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_name      VARCHAR(200) NOT NULL,
    address         TEXT NOT NULL,
    city            VARCHAR(100) NOT NULL,
    pincode         VARCHAR(10) NOT NULL,
    latitude        NUMERIC(10,8) NOT NULL,
    longitude       NUMERIC(11,8) NOT NULL,
    opening_time    TIME NOT NULL,
    closing_time    TIME NOT NULL,
    store_image     VARCHAR(500),
    status          VARCHAR(20) NOT NULL DEFAULT 'open',
    phone           VARCHAR(20),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_stores_location ON stores(latitude, longitude);
CREATE INDEX idx_stores_status   ON stores(status);

-- ── PRODUCTS ──────────────────────────────────────────────────
CREATE TABLE products (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    barcode         VARCHAR(50) NOT NULL,
    product_name    VARCHAR(200) NOT NULL,
    category        VARCHAR(100) NOT NULL,
    brand           VARCHAR(100),
    description     TEXT,
    price           NUMERIC(10,2) NOT NULL,
    mrp             NUMERIC(10,2) NOT NULL,
    stock_quantity  INTEGER NOT NULL DEFAULT 0,
    product_image   VARCHAR(500),
    gst_percentage  NUMERIC(5,2) NOT NULL DEFAULT 18.00,
    store_id        UUID NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_products_barcode  ON products(barcode);         -- Critical: sub-ms scan lookup
CREATE INDEX idx_products_store_id ON products(store_id);
CREATE INDEX idx_products_category ON products(category);
CREATE UNIQUE INDEX idx_products_barcode_store ON products(barcode, store_id);

-- ── CART ITEMS ────────────────────────────────────────────────
CREATE TABLE cart_items (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    product_id      UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    store_id        UUID NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    quantity        INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0),
    unit_price      NUMERIC(10,2) NOT NULL,
    total_price     NUMERIC(10,2) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, product_id, store_id)
);
CREATE INDEX idx_cart_user_store ON cart_items(user_id, store_id);

-- ── ORDERS ────────────────────────────────────────────────────
CREATE TABLE orders (
    id                          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                     UUID NOT NULL REFERENCES users(id),
    store_id                    UUID NOT NULL REFERENCES stores(id),
    order_number                VARCHAR(30) UNIQUE NOT NULL,
    subtotal                    NUMERIC(10,2) NOT NULL,
    discount_amount             NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    gst_amount                  NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    order_total                 NUMERIC(10,2) NOT NULL,
    payment_status              VARCHAR(20) NOT NULL DEFAULT 'pending',
    payment_method              VARCHAR(50),
    payment_reference           VARCHAR(200),
    qr_code                     TEXT,
    qr_image_url                VARCHAR(500),
    order_status                VARCHAR(20) NOT NULL DEFAULT 'active',
    receipt_url                 VARCHAR(500),
    loyalty_points_earned       INTEGER NOT NULL DEFAULT 0,
    loyalty_points_redeemed     INTEGER NOT NULL DEFAULT 0,
    created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at                TIMESTAMPTZ
);
CREATE INDEX idx_orders_user_id    ON orders(user_id);
CREATE INDEX idx_orders_status     ON orders(order_status);
CREATE INDEX idx_orders_created_at ON orders(created_at DESC);

-- ── ORDER ITEMS ───────────────────────────────────────────────
CREATE TABLE order_items (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id        UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id      UUID NOT NULL REFERENCES products(id),
    product_name    VARCHAR(200) NOT NULL,
    barcode         VARCHAR(50) NOT NULL,
    quantity        INTEGER NOT NULL,
    unit_price      NUMERIC(10,2) NOT NULL,
    gst_percentage  NUMERIC(5,2) NOT NULL,
    line_total      NUMERIC(10,2) NOT NULL
);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);

-- ── QR TOKENS ─────────────────────────────────────────────────
CREATE TABLE qr_tokens (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id        UUID NOT NULL REFERENCES orders(id),
    token_hash      VARCHAR(500) UNIQUE NOT NULL,
    is_used         BOOLEAN NOT NULL DEFAULT FALSE,
    expires_at      TIMESTAMPTZ NOT NULL,
    used_at         TIMESTAMPTZ,
    scanned_by      VARCHAR(100),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_qr_tokens_order_id ON qr_tokens(order_id);
CREATE INDEX idx_qr_tokens_used     ON qr_tokens(is_used);

-- ── AI CHAT HISTORY ───────────────────────────────────────────
CREATE TABLE ai_chat_history (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_id      VARCHAR(100) NOT NULL,
    message         TEXT NOT NULL,
    ai_response     TEXT NOT NULL,
    intent          VARCHAR(100),
    image_url       VARCHAR(500),
    tokens_used     INTEGER NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ai_chat_user_id    ON ai_chat_history(user_id);
CREATE INDEX idx_ai_chat_session_id ON ai_chat_history(session_id);
CREATE INDEX idx_ai_chat_created_at ON ai_chat_history(created_at DESC);

-- ── FRAUD EVENTS ──────────────────────────────────────────────
CREATE TABLE fraud_events (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID REFERENCES users(id),
    event_type      VARCHAR(50) NOT NULL,
    risk_score      INTEGER NOT NULL DEFAULT 0 CHECK (risk_score BETWEEN 0 AND 100),
    activity_log    TEXT NOT NULL,
    ip_address      VARCHAR(50),
    device_id       VARCHAR(200),
    resolved        BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_fraud_user_id    ON fraud_events(user_id);
CREATE INDEX idx_fraud_event_type ON fraud_events(event_type);
CREATE INDEX idx_fraud_created_at ON fraud_events(created_at DESC);

-- ── LOYALTY TRANSACTIONS ──────────────────────────────────────
CREATE TABLE loyalty_transactions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    order_id            UUID REFERENCES orders(id),
    transaction_type    VARCHAR(20) NOT NULL CHECK (transaction_type IN ('earn','redeem','expire','bonus')),
    points              INTEGER NOT NULL,
    balance_after       INTEGER NOT NULL,
    description         VARCHAR(300) NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_loyalty_user_id ON loyalty_transactions(user_id);

-- ── AUTO-UPDATE TRIGGER ───────────────────────────────────────
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at   BEFORE UPDATE ON users   FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_stores_updated_at  BEFORE UPDATE ON stores  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_products_updated_at BEFORE UPDATE ON products FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_cart_updated_at    BEFORE UPDATE ON cart_items FOR EACH ROW EXECUTE FUNCTION update_updated_at();
