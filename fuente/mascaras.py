"""Genera mascara.png (R=borde/terraza, G=revestimiento exterior, B=puerta) sobre img/piscina.png.
Uso: venv/bin/python mascaras.py  (requiere pillow y numpy)."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
im = Image.open('img/piscina.png').convert('RGB'); W, H = im.size
a = np.asarray(im).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
L = 0.299*r + 0.587*g + 0.114*b
def poly(pts):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return np.asarray(m) > 0
top = poly([(26,267),(160,244),(448,199),(616,217),(617,232),(352,372),(26,281)])
brown = (r > b + 18) & (r >= g)
deck = top & brown
door = poly([(47,296),(126,322),(127,471),(49,446)]) & brown
side = poly([(26,276),(352,366),(617,226),(614,338),(347,594),(42,449)])
clad = side & ~deck & ~door & (L < 140) & ~(b > r + 25)
def soft(m, rad=0.8):
    return np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(rad)))
out = np.stack([soft(deck), soft(clad), soft(door, 0.6)], -1)
Image.fromarray(out).save('mascara.png')
print('deck', deck.sum(), 'clad', clad.sum(), 'door', door.sum())
