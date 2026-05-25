import asyncio
import sys
import os
import uuid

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
from app.api.v1.ai import generate_recipe_plan, RecipePlanRequest

async def run_test(query: str):
    print(f"\n--- Testing Recipe Query: '{query}' ---")
    async with AsyncSessionLocal() as db:
        # Get store id (ApniDukaan)
        store_id = "66224d1f-94af-4741-b519-da402f9baf9f"
        
        # Mock request payload
        payload = RecipePlanRequest(
            recipe_query=query,
            store_id=store_id
        )
        
        # Call generate_recipe_plan
        try:
            res = await generate_recipe_plan(payload, db=db, current_user=None)
            print("Recipe Name:", res.recipe_name)
            print("Description:", res.description)
            print("Instructions count:", len(res.instructions))
            print("Ingredients:")
            for ing in res.ingredients:
                print(f"  - {ing.name} ({ing.quantity}) | Available: {ing.available} | Mapped to: {ing.product_name} | Barcode: {ing.barcode}")
        except Exception as e:
            print("Error executing generate_recipe_plan:", e)

async def main():
    # Test a few different queries
    await run_test("paneer butter masala")
    await run_test("maggi")
    await run_test("pizza")

if __name__ == '__main__':
    asyncio.run(main())
