#!/usr/bin/env python3
import os
from PIL import Image, ImageDraw, ImageFont

ARTIFACT_DIR = "/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb"
PDF_PATH = os.path.join(ARTIFACT_DIR, "scanngo_barcodes_catalog.pdf")

# 1. Define all products with their image names and values
products = [
    # User requested exact products
    {
        "name": "Amul Taaza Milk (Exact Manual)",
        "value": "8901262000012",
        "file": "user_milk_exact.png"
    },
    {
        "name": "Amul Taaza Milk (EAN-13 Standard)",
        "value": "8901262000017",
        "file": "user_milk_ean13.png"
    },
    {
        "name": "Bread (Exact Manual)",
        "value": "8901063012345",
        "file": "user_bread_exact.png"
    },
    {
        "name": "Bread (EAN-13 Standard)",
        "value": "8901063012349",
        "file": "user_bread_ean13.png"
    },
    # Seeded products
    {"name": "Amul Taaza Milk 1L", "value": "8901234561010", "file": "amul_taaza_milk_1l.png"},
    {"name": "Bisleri Water 1L", "value": "8901234561027", "file": "bisleri_water_1l.png"},
    {"name": "Coca Cola 600ml", "value": "8901234561034", "file": "coca_cola_600ml.png"},
    {"name": "Red Bull 250ml", "value": "8901234561041", "file": "red_bull_250ml.png"},
    {"name": "Tropicana Orange 1L", "value": "8901234561058", "file": "tropicana_orange_1l.png"},
    {"name": "Lay's Classic Salted 26g", "value": "8901234561065", "file": "lay's_classic_salted_26g.png"},
    {"name": "Maggi 2-Min Noodles 70g", "value": "8901234561072", "file": "maggi_2_minute_noodles_70g.png"},
    {"name": "Parle-G Biscuits 100g", "value": "8901234561089", "file": "parle_g_biscuits_100g.png"},
    {"name": "Dark Fantasy Cookies 75g", "value": "8901234561096", "file": "dark_fantasy_cookies_75g.png"},
    {"name": "Haldiram's Bhujia 200g", "value": "8901234561102", "file": "haldiram's_bhujia_200g.png"},
    {"name": "Amul Butter 500g", "value": "8901234561119", "file": "amul_butter_500g.png"},
    {"name": "Britannia Cheese Slices 10s", "value": "8901234561126", "file": "britannia_cheese_slices_10s.png"},
    {"name": "Mother Dairy Dahi 400g", "value": "8901234561133", "file": "mother_dairy_dahi_400g.png"},
    {"name": "India Gate Basmati Rice 1kg", "value": "8901234561140", "file": "india_gate_basmati_rice_1kg.png"},
    {"name": "Fortune Sunflower Oil 1L", "value": "8901234561157", "file": "fortune_sunflower_oil_1l.png"},
    {"name": "Tata Salt 1kg", "value": "8901234561164", "file": "tata_salt_1kg.png"},
    {"name": "MDH Garam Masala 50g", "value": "8901234561171", "file": "mdh_garam_masala_50g.png"},
    {"name": "Dove Soap 100g", "value": "8901234561188", "file": "dove_soap_100g.png"},
    {"name": "Colgate Toothpaste 150g", "value": "8901234561195", "file": "colgate_toothpaste_150g.png"},
    {"name": "Head & Shoulders Shampoo 200ml", "value": "8901234561201", "file": "head_&_shoulders_shampoo_200ml.png"},
    {"name": "McCain Fries 400g", "value": "8901234561218", "file": "mccain_fries_400g.png"},
    {"name": "Amul Vanilla Ice Cream 1L", "value": "8901234561225", "file": "amul_vanilla_ice_cream_1l.png"},
    {"name": "Britannia Brown Bread 400g", "value": "8901234561232", "file": "britannia_brown_bread_400g.png"},
    {"name": "English Oven Croissant", "value": "8901234561249", "file": "english_oven_croissant.png"},
    {"name": "Banana Bunch (6 pcs)", "value": "8901234561256", "file": "banana_bunch_6_pcs.png"},
    {"name": "Tomato 500g Pack", "value": "8901234561263", "file": "tomato_500g_pack.png"}
]

# 2. Dimensions for A4 at 150 DPI
PAGE_WIDTH = 1240
PAGE_HEIGHT = 1754

# Try to load Arial font
try:
    font_bold = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 26)
    font_regular = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
    font_title = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 36)
    font_subtitle = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)
except Exception:
    # Fallback to default
    font_bold = font_regular = font_title = font_subtitle = ImageFont.load_default()

def draw_header(draw, page_num):
    # Background Accent Top
    draw.rectangle([0, 0, PAGE_WIDTH, 120], fill="#F0F4F8")
    
    # Title
    draw.text((50, 40), "SCAN N GO - PRODUCT BARCODES CATALOG", fill="#0F2C59", font=font_title)
    
    # Subtitle or Page Num
    draw.text((PAGE_WIDTH - 200, 48), f"Page {page_num}", fill="#5A6A85", font=font_subtitle)
    
    # Divider line
    draw.line([0, 120, PAGE_WIDTH, 120], fill="#D3E0EA", width=3)

def create_page(items, page_num):
    page = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), color="#FFFFFF")
    draw = ImageDraw.Draw(page)
    
    # Draw header
    draw_header(draw, page_num)
    
    # Layout configuration
    start_x_col1 = 80
    start_x_col2 = 660
    col_width = 500
    row_height = 340
    start_y = 180
    
    for idx, item in enumerate(items):
        col = idx % 2
        row = idx // 2
        
        x = start_x_col1 if col == 0 else start_x_col2
        y = start_y + (row * row_height)
        
        # Draw clean border box for the product card
        draw.rectangle([x, y, x + col_width, y + row_height - 30], outline="#E1E8ED", width=2)
        
        # Draw Product Name (truncated if too long)
        name = item["name"]
        if len(name) > 30:
            name = name[:27] + "..."
        draw.text((x + 20, y + 20), name, fill="#1E2A38", font=font_bold)
        
        # Load and paste barcode image
        img_path = os.path.join(ARTIFACT_DIR, item["file"])
        if os.path.exists(img_path):
            with Image.open(img_path) as barcode_img:
                # Resize barcode if needed to fit beautifully
                # Original python-barcode images with ImageWriter are typically ~500x280 or similar
                # Let's resize proportionally to fit within 460 x 200
                max_w = 460
                max_h = 200
                w, h = barcode_img.size
                ratio = min(max_w / w, max_h / h)
                new_w = int(w * ratio)
                new_h = int(h * ratio)
                resized_barcode = barcode_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                
                # Paste centered inside the card
                paste_x = x + (col_width - new_w) // 2
                paste_y = y + 70 + (max_h - new_h) // 2
                page.paste(resized_barcode, (paste_x, paste_y))
        else:
            # Draw placeholder if image is missing
            draw.text((x + 100, y + 150), "[Barcode Image Missing]", fill="#D32F2F", font=font_regular)
            
        # Draw Barcode value at the bottom
        draw.text((x + 20, y + row_height - 65), f"Value: {item['value']}", fill="#5A6A85", font=font_regular)
        
    return page

def main():
    print("Generating PDF Catalog...")
    
    pages = []
    # 8 items per page (4 rows of 2 columns)
    items_per_page = 8
    
    for page_idx in range((len(products) + items_per_page - 1) // items_per_page):
        start = page_idx * items_per_page
        end = start + items_per_page
        page_items = products[start:end]
        
        page = create_page(page_items, page_idx + 1)
        pages.append(page)
        
    # Save all pages as a PDF
    if pages:
        pages[0].save(PDF_PATH, save_all=True, append_images=pages[1:])
        print(f"PDF Catalog successfully saved to: {PDF_PATH}")
    else:
        print("Error: No pages to save.")

if __name__ == "__main__":
    main()
