import uuid
import hashlib
import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.ai_fraud_loyalty import AiChatHistory
from app.schemas.schemas import AiChatRequest, AiChatResponse, RecipePlanRequest, RecipePlanResponse, RecipeIngredientItem
from app.models.product import Product
from app.core.redis_client import get_cached_ai_response, cache_ai_response
from app.core.config import settings
from app.core.s3_client import upload_ai_image

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


async def _call_gemini(prompt: str, history: list[dict] | None = None) -> str:
    """Call Gemini Flash API."""
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your-gemini-api-key":
        return "🔑 Gemini API Key is not configured on the server. Please add your GEMINI_API_KEY in the backend .env file."

    try:
        import httpx
        messages = []
        if history:
            for h in history[-5:]:  # Last 5 turns for context
                messages.append({"role": "user", "parts": [{"text": h["message"]}]})
                messages.append({"role": "model", "parts": [{"text": h["ai_response"]}]})
        messages.append({"role": "user", "parts": [{"text": prompt}]})

        system_prompt = (
            "You are the Scan N Go AI Shopping Assistant. "
            "Help users find products, compare prices, check availability, "
            "suggest healthier alternatives, and guide them through self-checkout. "
            "Be friendly, concise, and helpful. Always respond in the user's language."
        )

        models = ["gemini-2.5-flash", "gemini-2.0-flash"]
        for model in models:
            try:
                async with httpx.AsyncClient(timeout=30) as client:
                    gen_config = {"maxOutputTokens": 500, "temperature": 0.7}
                    if "2.5" in model:
                        gen_config["thinkingConfig"] = {"thinkingBudget": 0}

                    response = await client.post(
                        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                        f"?key={settings.GEMINI_API_KEY}",
                        json={
                            "system_instruction": {"parts": [{"text": system_prompt}]},
                            "contents": messages,
                            "generationConfig": gen_config,
                        },
                    )
                    data = response.json()
                    if response.status_code == 200:
                        return data["candidates"][0]["content"]["parts"][0]["text"]
                    
                    error_msg = data.get("error", {}).get("message", "Unknown error")
                    print(f"⚠️ Gemini Chat API model {model} returned {response.status_code}: {error_msg}. Trying next.")
            except Exception as e:
                print(f"⚠️ Gemini Chat API request failed for {model}: {e}. Trying next.")
                continue

        return "🚦 Server AI rate limit reached or all models failed. Please wait a minute and try again."
    except Exception as e:
        return f"Sorry, I'm having trouble right now. Please try again. ({str(e)[:50]})"


@router.post("/chat", response_model=AiChatResponse)
async def chat(
    payload: AiChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session_id = payload.session_id or uuid.uuid4().hex

    # Cache check (hash the message for key)
    msg_hash = hashlib.md5(payload.message.encode()).hexdigest()
    cached = await get_cached_ai_response(msg_hash)
    if cached:
        return AiChatResponse(response=cached, session_id=session_id, intent=None)

    # Fetch conversation history for this session
    history_result = await db.execute(
        select(AiChatHistory)
        .where(
            AiChatHistory.user_id == current_user.id,
            AiChatHistory.session_id == session_id,
        )
        .order_by(AiChatHistory.created_at.asc())
        .limit(10)
    )
    history = [{"message": h.message, "ai_response": h.ai_response} for h in history_result.scalars()]

    # Call Gemini
    ai_response = await _call_gemini(payload.message, history)

    # Simple intent detection
    intent = None
    msg_lower = payload.message.lower()
    if any(k in msg_lower for k in ["price", "cost", "how much"]):
        intent = "price_query"
    elif any(k in msg_lower for k in ["find", "where", "locate"]):
        intent = "product_search"
    elif any(k in msg_lower for k in ["checkout", "pay", "qr"]):
        intent = "checkout_help"

    # Save to DB
    chat_record = AiChatHistory(
        id=uuid.uuid4(),
        user_id=current_user.id,
        session_id=session_id,
        message=payload.message,
        ai_response=ai_response,
        intent=intent,
        tokens_used=len(payload.message.split()) + len(ai_response.split()),
    )
    db.add(chat_record)
    await db.flush()

    # Cache response
    await cache_ai_response(msg_hash, ai_response, ttl=3600)

    return AiChatResponse(response=ai_response, session_id=session_id, intent=intent)


@router.post("/analyze-product")
async def analyze_product_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """Upload a product image — AI identifies it and returns product details."""
    contents = await file.read()
    image_url = upload_ai_image(contents)
    # Future: pass image to Gemini Vision for product recognition
    return {
        "image_url": image_url,
        "message": "Image received. Product recognition coming soon.",
    }


@router.get("/history")
async def get_chat_history(
    session_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(AiChatHistory).where(AiChatHistory.user_id == current_user.id)
    if session_id:
        query = query.where(AiChatHistory.session_id == session_id)
    query = query.order_by(AiChatHistory.created_at.desc()).limit(50)
    result = await db.execute(query)
    chats = result.scalars().all()
    return [
        {"message": c.message, "response": c.ai_response, "intent": c.intent, "created_at": c.created_at}
        for c in chats
    ]


def _generate_smart_fallback(recipe_query: str) -> dict:
    """Dynamically compile a fallback recipe matching local store products based on query keywords."""
    query_lower = recipe_query.lower()
    dish_title = recipe_query.strip().title()
    
    ingredients = []
    instructions = []
    
    is_shake = any(k in query_lower for k in ["shake", "smoothie", "juice", "drink", "milkshake"])
    is_rice_dish = any(k in query_lower for k in ["rice", "pulao", "biryani", "khichdi"])
    is_bread_dish = any(k in query_lower for k in ["bread", "sandwich", "toast", "burger", "pav", "pizza"])
    is_curry_dish = any(k in query_lower for k in ["curry", "gravy", "masala", "tikka", "paneer", "dal", "korma", "sabji", "bhaji", "kofta", "aloo", "gobi", "chole", "rajma"])
    
    # 1. Main ingredient detection
    if "banana" in query_lower:
        ingredients.append({"name": "Banana Bunch (6 pcs)", "quantity": "1 bunch", "search_query": "banana"})
        instructions.append("Peel and slice the fresh bananas.")
    elif "orange" in query_lower:
        ingredients.append({"name": "Tropicana Orange 1L", "quantity": "1 glass", "search_query": "orange"})
        instructions.append("Pour chilled Tropicana Orange juice.")
    elif "fries" in query_lower or "potato" in query_lower:
        ingredients.append({"name": "McCain Fries 400g", "quantity": "200g", "search_query": "fries"})
        instructions.append("Deep fry or air-fry McCain Fries until golden brown and crispy.")
    elif "croissant" in query_lower:
        ingredients.append({"name": "English Oven Croissant", "quantity": "1 unit", "search_query": "croissant"})
        instructions.append("Warm the English Oven Croissant in an oven or toaster.")
    elif "biscuit" in query_lower or "cookie" in query_lower:
        ingredients.append({"name": "Dark Fantasy Cookies 75g", "quantity": "1 pack", "search_query": "cookies"})
        instructions.append("Serve Dark Fantasy Cookies as a delicious side snack.")
    elif is_rice_dish:
        ingredients.append({"name": "India Gate Basmati Rice 1kg", "quantity": "1 cup", "search_query": "rice"})
        instructions.append("Rinse and boil India Gate Basmati Rice until soft.")
    elif is_bread_dish:
        ingredients.append({"name": "Britannia Bread", "quantity": "4 slices", "search_query": "bread"})
        instructions.append("Prepare fresh slices of Britannia Bread.")
    else:
        # Default fallback main ingredient (marked as unavailable)
        ingredients.append({"name": f"Main ingredients for {dish_title}", "quantity": "1 unit", "search_query": recipe_query})
        instructions.append(f"Clean, chop, and prepare the primary ingredients for {dish_title}.")

    # 2. Dairy/Liquids
    if "milk" in query_lower or is_shake:
        ingredients.append({"name": "Amul Taaza Milk", "quantity": "1 cup", "search_query": "milk"})
        instructions.append("Blend or mix ingredients with cold Amul Taaza Milk.")
    elif any(k in query_lower for k in ["dahi", "curd", "yogurt", "gravy"]) or is_curry_dish:
        ingredients.append({"name": "Mother Dairy Dahi 400g", "quantity": "1 cup", "search_query": "dahi"})
        instructions.append("Stir in Mother Dairy Dahi for a creamy base.")
    
    # 3. Cheese/Butter/Oil
    if "cheese" in query_lower or is_bread_dish:
        ingredients.append({"name": "Britannia Cheese Slices 10s", "quantity": "2 slices", "search_query": "cheese"})
        instructions.append("Layer with Britannia Cheese Slices and melt.")
    
    if "butter" in query_lower:
        ingredients.append({"name": "Amul Butter 500g", "quantity": "1 tbsp", "search_query": "butter"})
        instructions.append("Melt Amul Butter in a pan for rich flavor.")
    elif "oil" in query_lower or any(k in query_lower for k in ["curry", "sabji", "sauté"]) or is_curry_dish:
        ingredients.append({"name": "Fortune Sunflower Oil 1L", "quantity": "1.5 tbsp", "search_query": "oil"})
        instructions.append("Sauté ingredients in Fortune Sunflower Oil.")
        
    # 4. Tomato
    if any(k in query_lower for k in ["tomato", "gravy", "curry", "sauce"]) or is_curry_dish:
        ingredients.append({"name": "Tomato 500g Pack", "quantity": "2 units", "search_query": "tomato"})
        instructions.append("Add chopped Tomato and cook until soft and pulpy.")
        
    # 5. Spices/Seasoning
    if any(k in query_lower for k in ["masala", "curry", "spicy", "tikka"]) or is_curry_dish:
        ingredients.append({"name": "MDH Garam Masala 50g", "quantity": "1 tsp", "search_query": "masala"})
        instructions.append("Season with aromatic MDH Garam Masala.")
        
    # 6. Basic Seasoning (Salt)
    if not is_shake and "sweet" not in query_lower:
        ingredients.append({"name": "Tata Salt 1kg", "quantity": "1 pinch", "search_query": "tata salt"})
        instructions.append("Adjust taste with a pinch of Tata Salt.")
        
    # 7. Ice Cream
    if any(k in query_lower for k in ["ice cream", "sweet", "dessert"]) or (is_shake and "banana" in query_lower):
        ingredients.append({"name": "Amul Vanilla Ice Cream 1L", "quantity": "1 scoop", "search_query": "ice cream"})
        instructions.append("Top with a scoop of rich Amul Vanilla Ice Cream.")

    # 8. Instructions completion
    instructions.append("Cook or mix all ingredients on medium heat/blend until consistency is perfect.")
    instructions.append(f"Serve {dish_title} hot and fresh!")

    return {
        "recipe_name": f"Home-Style {dish_title}",
        "description": f"A custom-tailored, quick home-style recipe plan for {dish_title}.",
        "prep_time": "5 mins",
        "cook_time": "15 mins",
        "instructions": instructions,
        "ingredients": ingredients
    }


def _get_fallback_recipe(recipe_query: str) -> dict:
    """Generate a high-quality mock recipe plan when Gemini API is rate-limited or unavailable."""
    query_lower = recipe_query.lower()
    
    # 1. Pizza (disentangled from Pasta)
    if "pizza" in query_lower:
        return {
            "recipe_name": "Quick Bread Pizza",
            "description": "A quick and delicious homemade pizza using bread slices as the base, loaded with tomatoes and melted cheese.",
            "prep_time": "10 mins",
            "cook_time": "10 mins",
            "instructions": [
                "Place Britannia Bread slices on a baking tray or hot pan.",
                "Spread a layer of butter and tomato sauce or chopped Tomato on the bread.",
                "Place Britannia Cheese Slices on top of the tomatoes.",
                "Toast in a pan covered with a lid, or bake at 200°C for 5-8 minutes until cheese is completely melted.",
                "Serve hot with a sprinkle of seasoning."
            ],
            "ingredients": [
                {"name": "Britannia Bread", "quantity": "4 slices", "search_query": "bread"},
                {"name": "Tomato", "quantity": "2 units", "search_query": "tomato"},
                {"name": "Britannia Cheese Slices", "quantity": "2 slices", "search_query": "cheese"},
                {"name": "Amul Butter", "quantity": "1 tbsp", "search_query": "butter"},
                {"name": "Tata Salt", "quantity": "1 pinch", "search_query": "tata salt"}
            ]
        }

    # 2. Pasta / Macaroni / Lasagna
    elif any(k in query_lower for k in ["pasta", "lasagna", "macaroni"]):
        return {
            "recipe_name": "Italian Creamy Cheese & Tomato Pasta",
            "description": "A comforting Italian dish featuring pasta tossed in rich butter, fresh tomatoes, and melted cheese slices.",
            "prep_time": "10 mins",
            "cook_time": "15 mins",
            "instructions": [
                "Boil pasta in water with a pinch of Tata Salt until al dente, then drain.",
                "Sauté chopped Tomato in Amul Butter in a separate skillet until softened.",
                "Stir in Britannia Cheese Slices until they melt and form a smooth, creamy sauce.",
                "Toss the pasta into the warm sauce, mix well, and serve immediately."
            ],
            "ingredients": [
                {"name": "Pasta", "quantity": "200g", "search_query": "pasta"},
                {"name": "Tomato", "quantity": "3 units", "search_query": "tomato"},
                {"name": "Amul Butter", "quantity": "2 tbsp", "search_query": "butter"},
                {"name": "Britannia Cheese Slices", "quantity": "3 slices", "search_query": "cheese"},
                {"name": "Tata Salt", "quantity": "1 tsp", "search_query": "tata salt"}
            ]
        }

    # 3. Gujarati cuisine (dhokla, thepla, khichdi, gujarati etc.)
    elif any(k in query_lower for k in ["gujarati", "dhokla", "thepla", "khichdi", "undhiyu", "handvo"]):
        return {
            "recipe_name": "Gujarati Masala Khichdi & Sweet Dahi",
            "description": "A classic, comforting Gujarati pressure-cooked rice dish made rich with butter and served with fresh dahi.",
            "prep_time": "10 mins",
            "cook_time": "20 mins",
            "instructions": [
                "Wash and clean India Gate Basmati Rice.",
                "Heat Fortune Sunflower Oil in a cooker, add cumin seeds, and sauté chopped Tomato.",
                "Stir in MDH Garam Masala and Tata Salt to spice the base.",
                "Add rice, water, and pressure cook for 3 whistles.",
                "Serve piping hot with a dollop of Amul Butter and a bowl of fresh Mother Dairy Dahi."
            ],
            "ingredients": [
                {"name": "India Gate Basmati Rice", "quantity": "1 cup", "search_query": "rice"},
                {"name": "Mother Dairy Dahi", "quantity": "1 cup", "search_query": "dahi"},
                {"name": "Fortune Sunflower Oil", "quantity": "2 tbsp", "search_query": "oil"},
                {"name": "MDH Garam Masala", "quantity": "1 tsp", "search_query": "masala"},
                {"name": "Tomato", "quantity": "1 unit", "search_query": "tomato"},
                {"name": "Amul Butter", "quantity": "1 tbsp", "search_query": "butter"},
                {"name": "Tata Salt", "quantity": "1 tsp", "search_query": "tata salt"}
            ]
        }
    
    # 4. Rajasthani cuisine (dal baati, churma, gatte, rajasthani etc.)
    elif any(k in query_lower for k in ["rajasthani", "dal baati", "gatte", "churma", "kadhi"]):
        return {
            "recipe_name": "Rajasthani Gatte ki Sabji (Dahi Curry)",
            "description": "A traditional, spicy Rajasthani curry of gram flour dumplings simmered in a rich spiced yogurt gravy.",
            "prep_time": "15 mins",
            "cook_time": "25 mins",
            "instructions": [
                "Prepare gram flour dough rolls, boil them in water, and slice into round dumplings (gatte).",
                "Whisk Mother Dairy Dahi with MDH Garam Masala and a pinch of turmeric.",
                "Heat Fortune Sunflower Oil in a pan and cook chopped Tomato until soft.",
                "Pour the whisked yogurt slowly while continuously stirring to prevent curdling.",
                "Add the boiled gatte, season with Tata Salt, simmer for 10 minutes, and serve hot."
            ],
            "ingredients": [
                {"name": "Mother Dairy Dahi", "quantity": "2 cups", "search_query": "dahi"},
                {"name": "Tomato", "quantity": "1 unit", "search_query": "tomato"},
                {"name": "Fortune Sunflower Oil", "quantity": "2 tbsp", "search_query": "oil"},
                {"name": "MDH Garam Masala", "quantity": "1.5 tsp", "search_query": "masala"},
                {"name": "Tata Salt", "quantity": "1 tsp", "search_query": "tata salt"}
            ]
        }
    
    # 5. Marathi / Maharashtrian cuisine (poha, misal, vada pav, marathi etc.)
    elif any(k in query_lower for k in ["marathi", "maharashtrian", "poha", "misal", "vada pav", "thalipeeth"]):
        return {
            "recipe_name": "Maharashtrian Kanda Poha & Cutting Chai",
            "description": "A popular Marathi breakfast of light, spiced flattened rice topped with crunchy bhujia, served with hot milk tea.",
            "prep_time": "5 mins",
            "cook_time": "10 mins",
            "instructions": [
                "Rinse the poha flakes under running water and let the excess moisture drain completely.",
                "Heat Fortune Sunflower Oil in a pan, add mustard seeds and sauté sliced onions.",
                "Add the drained poha, Tata Salt, and turmeric, mixing gently on low heat for 3 minutes.",
                "Brew tea in another pan with water, sugar, and pour in Amul Taaza Milk to bubble.",
                "Garnish the poha with a squeeze of lemon and Haldiram's Bhujia, and serve with hot tea."
            ],
            "ingredients": [
                {"name": "Poha (Flattened Rice)", "quantity": "2 cups", "search_query": "rice"},
                {"name": "Amul Taaza Milk (for Chai)", "quantity": "1/2 cup", "search_query": "milk"},
                {"name": "Fortune Sunflower Oil", "quantity": "1.5 tbsp", "search_query": "oil"},
                {"name": "Haldiram's Bhujia", "quantity": "3 tbsp", "search_query": "bhujia"},
                {"name": "Tata Salt", "quantity": "1 tsp", "search_query": "tata salt"}
            ]
        }

    # 6. Maggi noodles (specifically handled)
    elif "maggi" in query_lower or "noodle" in query_lower:
        return {
            "recipe_name": "Premium Butter Maggi Noodles",
            "description": "A delicious, comforting bowl of instant noodles made extra creamy with milk and butter.",
            "prep_time": "2 mins",
            "cook_time": "5 mins",
            "instructions": [
                "Boil 1.5 cups of water in a pan.",
                "Break the Maggi noodle cake into the boiling water and add the taste maker.",
                "Stir in 1 tablespoon of Amul Butter and 1/4 cup of Amul Milk for extra richness.",
                "Simmer for 2 minutes until the gravy thickens. Serve hot!"
            ],
            "ingredients": [
                {"name": "Maggi Noodles", "quantity": "1 pack", "search_query": "maggi"},
                {"name": "Amul Butter", "quantity": "1 tbsp", "search_query": "butter"},
                {"name": "Amul Milk", "quantity": "1/4 cup", "search_query": "milk"},
                {"name": "Tata Salt", "quantity": "1 pinch", "search_query": "tata salt"}
            ]
        }

    # 7. Tea / Chai (specifically handled)
    elif "tea" in query_lower or "chai" in query_lower:
        return {
            "recipe_name": "Authentic Masala Chai",
            "description": "A classic Indian beverage brewed with milk, aromatic tea leaves, and sugar.",
            "prep_time": "3 mins",
            "cook_time": "7 mins",
            "instructions": [
                "Bring 1 cup of water to boil in a saucepan.",
                "Add tea leaves and grated ginger or cardamom.",
                "Pour in 1 cup of Amul Milk and let it simmer until it bubbles up.",
                "Add sugar to taste, strain into a cup, and enjoy warm."
            ],
            "ingredients": [
                {"name": "Amul Milk", "quantity": "1 cup", "search_query": "milk"},
                {"name": "Sugar", "quantity": "2 tsp", "search_query": "sugar"},
                {"name": "Tea Leaves", "quantity": "2 tsp", "search_query": "tea"}
            ]
        }
    
    # 8. Sandwich / Bread (specifically handled)
    elif "sandwich" in query_lower or "bread" in query_lower:
        return {
            "recipe_name": "Golden Grilled Cheese Sandwich",
            "description": "Crispy toasted brown bread with a gooey, melted cheese filling.",
            "prep_time": "5 mins",
            "cook_time": "5 mins",
            "instructions": [
                "Butter two slices of brown bread on one side.",
                "Place Britannia Cheese Slices between the unbuttered sides.",
                "Grill on a hot pan until both sides are golden brown and cheese is melted."
            ],
            "ingredients": [
                {"name": "Britannia Brown Bread", "quantity": "2 slices", "search_query": "bread"},
                {"name": "Amul Butter", "quantity": "1 tbsp", "search_query": "butter"},
                {"name": "Britannia Cheese Slices", "quantity": "2 slices", "search_query": "cheese"}
            ]
        }

    # 9. Pav Bhaji (specifically handled)
    elif "pav bhaji" in query_lower or "bhaji" in query_lower:
        return {
            "recipe_name": "Mumbai-Style Pav Bhaji",
            "description": "A classic, buttery street food dish from Mumbai consisting of a thick, spiced vegetable curry served with soft toasted buns (bread).",
            "prep_time": "10 mins",
            "cook_time": "20 mins",
            "instructions": [
                "Boil and mash vegetables (potatoes, peas, cauliflower).",
                "Heat Fortune Sunflower Oil in a pan, add chopped onions and Tomato, and cook until soft.",
                "Stir in MDH Garam Masala and Tata Salt to create the spiced base.",
                "Add the mashed vegetables along with a splash of water and simmer for 10 minutes.",
                "Toast Britannia Brown Bread slices in Amul Butter on a griddle and serve hot with the bhaji."
            ],
            "ingredients": [
                {"name": "Britannia Brown Bread", "quantity": "4 slices", "search_query": "bread"},
                {"name": "Tomato", "quantity": "2 units", "search_query": "tomato"},
                {"name": "Amul Butter", "quantity": "3 tbsp", "search_query": "butter"},
                {"name": "Fortune Sunflower Oil", "quantity": "2 tbsp", "search_query": "oil"},
                {"name": "MDH Garam Masala", "quantity": "2 tsp", "search_query": "masala"},
                {"name": "Tata Salt", "quantity": "1 tsp", "search_query": "tata salt"}
            ]
        }

    # 10. Desserts / Sweets (specifically handled)
    elif any(k in query_lower for k in ["sweet", "dessert", "ice cream", "croissant"]):
        return {
            "recipe_name": "Warm Croissant with Vanilla Ice Cream",
            "description": "A delicious fusion dessert of a toasted butter croissant topped with creamy vanilla ice cream.",
            "prep_time": "2 mins",
            "cook_time": "3 mins",
            "instructions": [
                "Heat the English Oven Croissant in an oven or hot pan for 1 minute.",
                "Cut the croissant in half and place on a dessert plate.",
                "Top it with a large scoop of rich Amul Vanilla Ice Cream and serve immediately."
            ],
            "ingredients": [
                {"name": "English Oven Croissant", "quantity": "1 unit", "search_query": "croissant"},
                {"name": "Amul Vanilla Ice Cream", "quantity": "1 scoop", "search_query": "ice cream"}
            ]
        }

    # 11. Generic Italian cuisine fallback (when not specifically matching pizza or pasta)
    elif "italian" in query_lower:
        # Default Italian to Creamy Pasta
        return {
            "recipe_name": "Italian Creamy Cheese & Tomato Pasta",
            "description": "A comforting Italian dish featuring pasta tossed in rich butter, fresh tomatoes, and melted cheese slices.",
            "prep_time": "10 mins",
            "cook_time": "15 mins",
            "instructions": [
                "Boil pasta in water with a pinch of Tata Salt until al dente, then drain.",
                "Sauté chopped Tomato in Amul Butter in a separate skillet until softened.",
                "Stir in Britannia Cheese Slices until they melt and form a smooth, creamy sauce.",
                "Toss the pasta into the warm sauce, mix well, and serve immediately."
            ],
            "ingredients": [
                {"name": "Pasta", "quantity": "200g", "search_query": "pasta"},
                {"name": "Tomato", "quantity": "3 units", "search_query": "tomato"},
                {"name": "Amul Butter", "quantity": "2 tbsp", "search_query": "butter"},
                {"name": "Britannia Cheese Slices", "quantity": "3 slices", "search_query": "cheese"},
                {"name": "Tata Salt", "quantity": "1 tsp", "search_query": "tata salt"}
            ]
        }

    # 12. Generic Indian staples
    elif any(k in query_lower for k in ["indian", "staples"]):
        return {
            "recipe_name": "Classic Indian Basmati Pulao",
            "description": "A fragrant, spiced Indian rice preparation cooked with aromatic MDH spices, butter, and tomatoes.",
            "prep_time": "10 mins",
            "cook_time": "15 mins",
            "instructions": [
                "Rinse India Gate Basmati Rice and soak in water for 15 minutes.",
                "In a pot, melt Amul Butter and sauté chopped Tomato.",
                "Stir in MDH Garam Masala and Tata Salt to release aromatic oils.",
                "Add the soaked rice and hot water, cover, and simmer until fully cooked.",
                "Serve hot with a side of refreshing Mother Dairy Dahi."
            ],
            "ingredients": [
                {"name": "India Gate Basmati Rice", "quantity": "1 kg", "search_query": "rice"},
                {"name": "Tomato", "quantity": "2 units", "search_query": "tomato"},
                {"name": "Amul Butter", "quantity": "2 tbsp", "search_query": "butter"},
                {"name": "MDH Garam Masala", "quantity": "1 tsp", "search_query": "masala"},
                {"name": "Tata Salt", "quantity": "1 tsp", "search_query": "tata salt"},
                {"name": "Mother Dairy Dahi", "quantity": "1 cup", "search_query": "dahi"}
            ]
        }
    
    # 13. Ultimate smart keyword-based fallback for unrecognized queries
    else:
        return _generate_smart_fallback(recipe_query)


async def _call_gemini_recipe(recipe_query: str, available_products: list[str] | None = None) -> dict:
    """Call Gemini API (trying 2.0 and 1.5 flash) to generate a structured recipe, falling back if rate-limited or unconfigured."""
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your-gemini-api-key":
        print("⚠️ Gemini API key is missing or placeholder. Using fallback recipe.")
        return _get_fallback_recipe(recipe_query)

    import httpx
    
    product_list_str = ", ".join(available_products) if available_products else "None"
    system_prompt = (
        "You are the Scan N Go AI Recipe Planner.\n"
        "Generate a recipe plan based on the user's query.\n"
        "You MUST respond ONLY with a JSON object. Do not include markdown code block formatting (like ```json). "
        "The JSON object must match this schema exactly:\n"
        "{\n"
        "  \"recipe_name\": \"Name of recipe\",\n"
        "  \"description\": \"Brief description\",\n"
        "  \"prep_time\": \"Prep time e.g. 10 mins\",\n"
        "  \"cook_time\": \"Cook time e.g. 20 mins\",\n"
        "  \"instructions\": [\"Step 1\", \"Step 2\", ...],\n"
        "  \"ingredients\": [\n"
        "    {\n"
        "      \"name\": \"Ingredient name\",\n"
        "      \"quantity\": \"Quantity required\",\n"
        "      \"search_query\": \"A short keyword to match a product in the available products list (e.g., use 'dahi' for yogurt, 'bread' for sliced bread, 'oil' for sunflower oil)\"\n"
        "    }\n"
        "  ]\n"
        "}\n\n"
        "Do NOT include any empty ingredients, trailing separators, or punctuation-only elements in the ingredients or instructions.\n"
        "You must try to map the ingredients to the available products in the store database. "
        "For example, if the recipe calls for 'yogurt' or 'curd', and 'Mother Dairy Dahi 400g' is in the available products list, use 'dahi' as the search_query. "
        "If the recipe calls for 'cooking oil' and 'Fortune Sunflower Oil 1L' is available, use 'oil' as the search_query.\n"
        f"Available products in this store that you should prioritize mapping your ingredients to: {product_list_str}."
    )

    models = ["gemini-2.5-flash", "gemini-2.0-flash"]
    for model in models:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                gen_config = {
                    "maxOutputTokens": 4000, 
                    "temperature": 0.5,
                    "responseMimeType": "application/json"
                }
                if "2.5" in model:
                    gen_config["thinkingConfig"] = {"thinkingBudget": 0}

                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                    f"?key={settings.GEMINI_API_KEY}",
                    json={
                        "system_instruction": {"parts": [{"text": system_prompt}]},
                        "contents": [{"role": "user", "parts": [{"text": f"Generate a recipe for: {recipe_query}"}]}],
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
            
    # If all models fail, return fallback recipe
    print("⚠️ All Gemini models failed or rate-limited. Using fallback recipe.")
    return _get_fallback_recipe(recipe_query)


@router.post("/recipe-plan", response_model=RecipePlanResponse)
async def generate_recipe_plan(
    payload: RecipePlanRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    store_id = uuid.UUID(payload.store_id)
    
    # 1. Fetch available store products to help Gemini match ingredients perfectly
    try:
        db_result = await db.execute(
            select(Product.product_name).where(
                Product.store_id == store_id,
                Product.is_active == True
            )
        )
        product_names = [r[0] for r in db_result.all()]
    except Exception as e:
        print(f"⚠️ Failed to fetch available products: {e}")
        product_names = []
        
    # 2. Call Gemini to get recipe
    recipe_dict = await _call_gemini_recipe(payload.recipe_query, product_names)
    
    # Clean ingredients and instructions to avoid empty or comma-only rows
    import string
    
    def is_valid_item(item_name: str) -> bool:
        if not item_name or not isinstance(item_name, str):
            return False
        clean = item_name.strip()
        if not clean:
            return False
        # Reject if it's purely punctuation and whitespace
        if all(c in string.punctuation or c.isspace() for c in clean):
            return False
        # Reject single character non-alphanumeric entries
        if len(clean) == 1 and not clean.isalnum():
            return False
        return True

    raw_ingredients = recipe_dict.get("ingredients", [])
    if not isinstance(raw_ingredients, list):
        raw_ingredients = []
    
    cleaned_ingredients = []
    for ing in raw_ingredients:
        if not isinstance(ing, dict):
            continue
        name = ing.get("name", "")
        if is_valid_item(name):
            cleaned_ingredients.append(ing)
    recipe_dict["ingredients"] = cleaned_ingredients

    raw_instructions = recipe_dict.get("instructions", [])
    if not isinstance(raw_instructions, list):
        raw_instructions = []
        
    cleaned_instructions = []
    for inst in raw_instructions:
        if is_valid_item(inst):
            cleaned_instructions.append(inst.strip())
    recipe_dict["instructions"] = cleaned_instructions

    # 3. Map ingredients to products in the store
    ingredients_out = []
    
    for ing in recipe_dict.get("ingredients", []):
        name = ing.get("name", "")
        quantity = ing.get("quantity", "")
        search_query = ing.get("search_query", name)
        if not isinstance(search_query, str):
            search_query = name
        search_query = search_query.strip()
        
        # Look up product in DB for this store matching search query
        product = None
        for term in [search_query, name]:
            if not isinstance(term, str):
                continue
            term_clean = term.strip()
            if not is_valid_item(term_clean):
                continue
                
            db_result = await db.execute(
                select(Product).where(
                    Product.store_id == store_id,
                    Product.is_active == True,
                    Product.product_name.ilike(f"%{term_clean}%")
                )
            )
            matching_products = list(db_result.scalars().all())
            if matching_products:
                import re
                def match_score(p):
                    p_name = p.product_name.lower()
                    t = term_clean.lower()
                    if p_name == t:
                        return 0
                    if p_name.startswith(t):
                        return 1
                    if re.search(rf"\b{re.escape(t)}\b", p_name):
                        return 2
                    return 3
                
                matching_products.sort(key=lambda p: (match_score(p), len(p.product_name)))
                product = matching_products[0]
                break
                
        if product:
            ingredients_out.append(
                RecipeIngredientItem(
                    name=name,
                    quantity=quantity,
                    available=True,
                    product_id=product.id,
                    product_name=product.product_name,
                    price=float(product.price),
                    image=product.product_image,
                    barcode=product.barcode
                )
            )
        else:
            ingredients_out.append(
                RecipeIngredientItem(
                    name=name,
                    quantity=quantity,
                    available=False
                )
            )
            
    return RecipePlanResponse(
        recipe_name=recipe_dict.get("recipe_name", payload.recipe_query),
        description=recipe_dict.get("description", ""),
        prep_time=recipe_dict.get("prep_time", "N/A"),
        cook_time=recipe_dict.get("cook_time", "N/A"),
        instructions=recipe_dict.get("instructions", []),
        ingredients=ingredients_out
    )

