#!/usr/bin/env python3
import os
import barcode
from barcode.writer import ImageWriter
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL_SYNC", "postgresql://scanngo_user:strongpassword@127.0.0.1:5432/scanngo_db")
ARTIFACT_DIR = os.environ.get("ARTIFACT_DIR", "/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb")

# 26 products mapped to correct unique 12-digit prefixes.
# The python-barcode package will compute the 13th check digit.
product_mappings = {
    "Amul Taaza Milk 1L": "890123456101",
    "Bisleri Water 1L": "890123456102",
    "Coca Cola 600ml": "890123456103",
    "Red Bull 250ml": "890123456104",
    "Tropicana Orange 1L": "890123456105",
    "Lay's Classic Salted 26g": "890123456106",
    "Maggi 2-Minute Noodles 70g": "890123456107",
    "Parle-G Biscuits 100g": "890123456108",
    "Dark Fantasy Cookies 75g": "890123456109",
    "Haldiram's Bhujia 200g": "890123456110",
    "Amul Butter 500g": "890123456111",
    "Britannia Cheese Slices 10s": "890123456112",
    "Mother Dairy Dahi 400g": "890123456113",
    "India Gate Basmati Rice 1kg": "890123456114",
    "Fortune Sunflower Oil 1L": "890123456115",
    "Tata Salt 1kg": "890123456116",
    "MDH Garam Masala 50g": "890123456117",
    "Dove Soap 100g": "890123456118",
    "Colgate Toothpaste 150g": "890123456119",
    "Head & Shoulders Shampoo 200ml": "890123456120",
    "McCain Fries 400g": "890123456121",
    "Amul Vanilla Ice Cream 1L": "890123456122",
    "Britannia Brown Bread 400g": "890123456123",
    "English Oven Croissant": "890123456124",
    "Banana Bunch (6 pcs)": "890123456125",
    "Tomato 500g Pack": "890123456126"
}

def main():
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    
    print("Connecting to DB and updating barcodes...")
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    ean13 = barcode.get_class('ean13')
    c128 = barcode.get_class('code128')
    
    # Store the actual full barcodes generated for reporting
    results = []
    
    with Session() as session:
        for name, prefix in product_mappings.items():
            # Generate the barcode using the library (ean13 computes check digit)
            bar = ean13(prefix, writer=ImageWriter())
            full_barcode = bar.get_fullcode()
            
            # Save the barcode image in the artifacts folder
            filename = name.lower().replace(" ", "_").replace("(", "").replace(")", "").replace("-", "_").replace(".", "")
            image_path = os.path.join(ARTIFACT_DIR, filename)
            bar.save(image_path)
            print(f"Generated EAN-13 barcode image: {filename}.png ({full_barcode})")
            
            # Update database product records with matching name
            res = session.execute(
                text("UPDATE products SET barcode = :new_barcode WHERE product_name = :product_name"),
                {"new_barcode": full_barcode, "product_name": name}
            )
            print(f"Updated DB: '{name}' barcode set to {full_barcode} (Rows affected: {res.rowcount})")
            results.append((name, full_barcode, f"{filename}.png"))
            
        session.commit()
        print("Database transaction committed successfully!")

    # Write scannable product page / markdown catalog
    catalog_path = os.path.join(ARTIFACT_DIR, "barcodes.md")
    with open(catalog_path, "w") as f:
        f.write("# Scannable Product Barcodes Catalog\n\n")
        f.write("Use your mobile app's barcode scanner or simulator to scan or type the barcodes below.\n\n")
        f.write("> [!TIP]\n")
        f.write("> Download the printable PDF version of this catalog here: [scanngo_barcodes_catalog.pdf](file:///Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb/scanngo_barcodes_catalog.pdf)\n\n")
        f.write("> [!NOTE]\n")
        f.write("> All database products have been synchronized with mathematically correct EAN-13 barcodes.\n\n")
        
        f.write("## 1. User Requested Products\n\n")
        
        f.write("### 🥛 Amul Taaza Milk\n")
        f.write("* **Exact Barcode Value**: `8901262000012` (Scan the Code-128 or type manually)\n")
        f.write("![Amul Taaza Milk - Exact Barcode](/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb/user_milk_exact.png)\n\n")
        f.write("* **Standard EAN-13 Checksum Value**: `8901262000017` (Correct EAN-13 check digit)\n")
        f.write("![Amul Taaza Milk - EAN-13 Barcode](/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb/user_milk_ean13.png)\n\n")
        
        f.write("### 🍞 Bread\n")
        f.write("* **Exact Barcode Value**: `8901063012345` (Scan the Code-128 or type manually)\n")
        f.write("![Bread - Exact Barcode](/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb/user_bread_exact.png)\n\n")
        f.write("* **Standard EAN-13 Checksum Value**: `8901063012349` (Correct EAN-13 check digit)\n")
        f.write("![Bread - EAN-13 Barcode](/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb/user_bread_ean13.png)\n\n")
        
        f.write("## 2. Seeded Store Products Catalog (26 Items)\n\n")
        f.write("| Product Name | EAN-13 Barcode | Scannable Barcode Image |\n")
        f.write("| --- | --- | --- |\n")
        for name, barcode_val, img_name in results:
            f.write(f"| {name} | `{barcode_val}` | ![{name}](/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb/{img_name}) |\n")
            
    print("Catalog barcodes.md updated successfully!")

if __name__ == '__main__':
    main()
