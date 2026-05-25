import os
import barcode
from barcode.writer import ImageWriter

def main():
    artifact_dir = "/Users/sutharmayur/.gemini/antigravity/brain/719cc6a4-9062-43d7-a829-eb6900d1c3eb/"
    os.makedirs(artifact_dir, exist_ok=True)
    
    # 1. User's exact barcode (as Code-128 so it prints exactly user's numbers)
    c128 = barcode.get_class('code128')
    
    # Amul Taaza Milk (User) -> 8901262000012
    bar_user_milk = c128('8901262000012', writer=ImageWriter())
    bar_user_milk.save(os.path.join(artifact_dir, 'user_milk_exact'))
    print("Generated user_milk_exact.png")
    
    # Bread (User) -> 8901063012345
    bar_user_bread = c128('8901063012345', writer=ImageWriter())
    bar_user_bread.save(os.path.join(artifact_dir, 'user_bread_exact'))
    print("Generated user_bread_exact.png")
    
    # 2. User's EAN-13 corrected barcode
    ean13 = barcode.get_class('ean13')
    
    # Amul Taaza Milk (User corrected to EAN-13 check digit 7) -> 8901262000017
    # Note: EAN13 in python-barcode only takes 12 digits and automatically appends check digit.
    # So we pass first 12 digits of 8901262000017, i.e., '890126200001'
    bar_user_milk_ean = ean13('890126200001', writer=ImageWriter())
    bar_user_milk_ean.save(os.path.join(artifact_dir, 'user_milk_ean13'))
    print("Generated user_milk_ean13.png")
    
    # Bread (User corrected to EAN-13 check digit 9) -> 8901063012349
    # Pass first 12 digits: '890106301234'
    bar_user_bread_ean = ean13('890106301234', writer=ImageWriter())
    bar_user_bread_ean.save(os.path.join(artifact_dir, 'user_bread_ean13'))
    print("Generated user_bread_ean13.png")
    
    # 3. Seeded barcodes (originally in the seed script as EAN-13)
    # Amul Taaza Milk 1L -> 8901234567890 (first 12 digits: '890123456789')
    bar_seed_milk = ean13('890123456789', writer=ImageWriter())
    bar_seed_milk.save(os.path.join(artifact_dir, 'seed_milk_ean13'))
    print("Generated seed_milk_ean13.png")
    
    # Britannia Brown Bread 400g -> 8901234567912 (first 12 digits: '890123456791')
    bar_seed_bread = ean13('890123456791', writer=ImageWriter())
    bar_seed_bread.save(os.path.join(artifact_dir, 'seed_bread_ean13'))
    print("Generated seed_bread_ean13.png")
    
    print("All barcodes generated successfully!")

if __name__ == '__main__':
    main()
