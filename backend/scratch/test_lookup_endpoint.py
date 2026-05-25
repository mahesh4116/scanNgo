import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.db.session import AsyncSessionLocal
from app.models.store import Store
from app.models.product import Product
from app.models.user import User
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.ai_fraud_loyalty import AiChatHistory, FraudEvent, LoyaltyTransaction
from app.models.qr_token import QRToken

from app.api.v1.merchant import lookup_merchant_product

async def run_lookup(barcode: str):
    print(f"\n--- Testing Barcode Lookup for: '{barcode}' ---")
    async with AsyncSessionLocal() as db:
        mock_user = User(role="store_owner")
        
        try:
            res = await lookup_merchant_product(barcode=barcode, db=db, merchant=mock_user)
            print("Product Name:", res.product_name)
            print("Category:", res.category)
            print("Brand:", res.brand)
            print("Description:", res.description)
            print("Price:", res.price)
            print("MRP:", res.mrp)
        except Exception as e:
            print("Error executing lookup:", e)

async def main():
    # 1. Test milk barcode in DB
    await run_lookup("8901262000012")
    # 2. Test milk variation in DB
    await run_lookup("8901262000017")
    # 3. Test bread barcode in DB
    await run_lookup("8901063012345")
    # 4. Test a completely new barcode (Colgate Toothpaste) to hit Gemini Flash AI
    await run_lookup("8901120000085")

if __name__ == '__main__':
    asyncio.run(main())
