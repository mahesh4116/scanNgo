from PIL import Image
import numpy as np

img = Image.open('app/src/main/res/drawable/scanngo_logo.png').convert("RGBA")
data = np.array(img)

r, g, b, a = data.T
bg_areas = (r > 230) & (g > 230) & (b > 230)

data[..., :-1][bg_areas.T] = (0, 0, 0)
data[..., -1][bg_areas.T] = 0

res_img = Image.fromarray(data)
res_img.save('app/src/main/res/drawable/scanngo_logo_transparent.png')
print("Background removed successfully")
