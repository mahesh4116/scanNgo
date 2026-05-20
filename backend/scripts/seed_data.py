#!/usr/bin/env python3
"""
Scan N Go — Demo Seed Data Script
Creates 3 stores and ~30 products across multiple categories.

Usage:
    cd backend
    DATABASE_URL_SYNC=postgresql://scanngo_user:strongpassword@localhost:5432/scanngo_db \
    python scripts/seed_data.py

Requirements:
    - Database must be up and migrations applied (alembic upgrade head)
"""
import sys
import os
import uuid
from datetime import time
from decimal import Decimal

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.environ.get(
    "DATABASE_URL_SYNC",
    "postgresql://scanngo_user:strongpassword@localhost:5432/scanngo_db",
)

engine = create_engine(DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine)


def seed():
    with Session() as session:
        print("🌱 Starting seed...")

        # ── Stores ────────────────────────────────────────────────────────────
        stores = [
            {
                "id": uuid.uuid4(),
                "store_name": "Scan N Go — Bandra West",
                "address": "Shop 12, Turner Road, Bandra West",
                "city": "Mumbai",
                "pincode": "400050",
                "latitude": Decimal("19.06078"),
                "longitude": Decimal("72.83679"),
                "opening_time": time(8, 0),
                "closing_time": time(23, 0),
                "phone": "+919876543210",
                "status": "open",
            },
            {
                "id": uuid.uuid4(),
                "store_name": "Scan N Go — Koramangala",
                "address": "4th Block, 80 Feet Road, Koramangala",
                "city": "Bengaluru",
                "pincode": "560034",
                "latitude": Decimal("12.93490"),
                "longitude": Decimal("77.61770"),
                "opening_time": time(7, 0),
                "closing_time": time(22, 30),
                "phone": "+919876543211",
                "status": "open",
            },
            {
                "id": uuid.uuid4(),
                "store_name": "Scan N Go — Connaught Place",
                "address": "Block A, Connaught Place, Central Delhi",
                "city": "New Delhi",
                "pincode": "110001",
                "latitude": Decimal("28.63283"),
                "longitude": Decimal("77.21896"),
                "opening_time": time(9, 0),
                "closing_time": time(21, 0),
                "phone": "+919876543212",
                "status": "open",
            },
        ]

        for s in stores:
            session.execute(
                text("""
                    INSERT INTO stores (id, store_name, address, city, pincode, latitude, longitude,
                                       opening_time, closing_time, phone, status)
                    VALUES (:id, :store_name, :address, :city, :pincode, :latitude, :longitude,
                            :opening_time, :closing_time, :phone, :status)
                    ON CONFLICT DO NOTHING
                """),
                s,
            )
        session.commit()
        print(f"✅ {len(stores)} stores created")

        # ── Products ──────────────────────────────────────────────────────────
        product_templates = [
            # Beverages
            ("8901234567890", "Amul Taaza Milk 1L", "Beverages", "Amul",    "Fresh toned milk",         55.0,  60.0,  100, 5.0),
            ("8901234567891", "Bisleri Water 1L",   "Beverages", "Bisleri", "Purified drinking water",   20.0,  20.0,  200, 0.0),
            ("8901234567892", "Coca Cola 600ml",    "Beverages", "Coke",    "Refreshing carbonated drink",40.0,  40.0,   80, 12.0),
            ("8901234567893", "Red Bull 250ml",     "Beverages", "Red Bull","Energy drink",             115.0, 125.0,   50, 12.0),
            ("8901234567894", "Tropicana Orange 1L","Beverages", "Tropicana","100% orange juice",        95.0, 110.0,   60, 12.0),
            # Snacks
            ("8901234567895", "Lay's Classic Salted 26g",  "Snacks", "Lay's",   "Potato chips",          20.0,  20.0, 150, 12.0),
            ("8901234567896", "Maggi 2-Minute Noodles 70g","Snacks", "Nestlé",  "Instant noodles",       14.0,  14.0, 200, 12.0),
            ("8901234567897", "Parle-G Biscuits 100g",     "Snacks", "Parle",   "Classic glucose biscuit", 10.0, 10.0, 300, 0.0),
            ("8901234567898", "Dark Fantasy Cookies 75g",  "Snacks", "Sunfeast","Chocolate-filled cookies",30.0,  35.0, 120, 12.0),
            ("8901234567899", "Haldiram's Bhujia 200g",    "Snacks", "Haldiram","Crispy sev bhujia",      80.0,  85.0,  70, 12.0),
            # Dairy
            ("8901234567900", "Amul Butter 500g",          "Dairy",  "Amul",    "Pasteurised table butter",290.0,300.0,  40, 12.0),
            ("8901234567901", "Britannia Cheese Slices 10s","Dairy", "Britannia","Processed cheese slices", 75.0, 80.0,  60, 12.0),
            ("8901234567902", "Mother Dairy Dahi 400g",    "Dairy",  "Mother Dairy","Fresh curd",          45.0,  50.0,  80, 5.0),
            # Staples
            ("8901234567903", "India Gate Basmati Rice 1kg","Staples","India Gate","Long grain basmati",   90.0, 100.0,  90, 5.0),
            ("8901234567904", "Fortune Sunflower Oil 1L",  "Staples","Fortune","Refined sunflower oil",  145.0, 150.0,  50, 5.0),
            ("8901234567905", "Tata Salt 1kg",             "Staples","Tata",   "Iodised salt",            24.0,  25.0, 200, 0.0),
            ("8901234567906", "MDH Garam Masala 50g",      "Staples","MDH",    "Aromatic spice blend",    42.0,  45.0, 100, 5.0),
            # Personal Care
            ("8901234567907", "Dove Soap 100g",            "Personal Care","Dove","Moisturising soap",    50.0,  55.0,  80, 18.0),
            ("8901234567908", "Colgate Toothpaste 150g",   "Personal Care","Colgate","Cavity protection", 80.0,  85.0,  90, 18.0),
            ("8901234567909", "Head & Shoulders Shampoo 200ml","Personal Care","P&G","Anti-dandruff",     200.0,220.0,  45, 18.0),
            # Frozen
            ("8901234567910", "McCain Fries 400g",         "Frozen", "McCain", "Golden crispy fries",    130.0, 145.0,  40, 12.0),
            ("8901234567911", "Amul Vanilla Ice Cream 1L", "Frozen", "Amul",   "Classic vanilla ice cream",195.0,210.0, 25, 12.0),
            # Bakery
            ("8901234567912", "Britannia Brown Bread 400g","Bakery", "Britannia","Whole wheat bread",      45.0,  48.0,  60, 0.0),
            ("8901234567913", "English Oven Croissant",    "Bakery", "English Oven","Butter croissant",    35.0,  40.0,  30, 5.0),
            # Fruits & Veg (approximate — real stores have by-weight)
            ("8901234567914", "Banana Bunch (6 pcs)",      "Fruits","Local",   "Fresh bananas",           40.0,  40.0,  50, 0.0),
            ("8901234567915", "Tomato 500g Pack",          "Vegetables","Local","Fresh tomatoes",          30.0,  30.0,  80, 0.0),
        ]

        inserted_products = 0
        for store in stores:
            store_id = store["id"]
            for template in product_templates:
                barcode, name, cat, brand, desc, price, mrp, qty, gst = template
                session.execute(
                    text("""
                        INSERT INTO products (id, barcode, product_name, category, brand,
                                             description, price, mrp, stock_quantity,
                                             gst_percentage, store_id, is_active)
                        VALUES (:id, :barcode, :product_name, :category, :brand,
                                :description, :price, :mrp, :stock_quantity,
                                :gst_percentage, :store_id, true)
                        ON CONFLICT (barcode, store_id) DO NOTHING
                    """),
                    {
                        "id": uuid.uuid4(),
                        "barcode": barcode,
                        "product_name": name,
                        "category": cat,
                        "brand": brand,
                        "description": desc,
                        "price": price,
                        "mrp": mrp,
                        "stock_quantity": qty,
                        "gst_percentage": gst,
                        "store_id": store_id,
                    },
                )
                inserted_products += 1
        session.commit()
        print(f"✅ {inserted_products} products created across {len(stores)} stores")
        print("\n🎉 Seed complete! Run the app and try scanning:")
        print("   Barcode: 8901234567895  (Lay's chips)")
        print("   Barcode: 8901234567890  (Amul Milk)")


if __name__ == "__main__":
    seed()
