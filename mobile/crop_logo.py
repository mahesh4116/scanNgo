from PIL import Image
import numpy as np

img = Image.open('app/src/main/res/drawable/scanngo_logo_transparent.png').convert("RGBA")
data = np.array(img)

non_empty_columns = np.where(data[:, :, 3].max(axis=0) > 10)[0]
non_empty_rows = np.where(data[:, :, 3].max(axis=1) > 10)[0]

if len(non_empty_columns) and len(non_empty_rows):
    cropBox = (min(non_empty_columns), min(non_empty_rows), max(non_empty_columns) + 1, max(non_empty_rows) + 1)
    cropped = img.crop(cropBox)
    cropped.save('app/src/main/res/drawable/scanngo_logo_transparent.png')
    print(f"Cropped to {cropBox}")
else:
    print("Image is entirely empty")
