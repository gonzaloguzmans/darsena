"""Arma catalogo.html (catálogo de la piscina contenedor) incrustando fotos, máscara y muestras.
Uso: <venv con pillow y numpy>/bin/python construir.py   (antes: mascaras.py si cambió la foto)
Fuentes en img/: piscina.png (foto base de Juan Carlos), sala-tecnica.png y recortes de muestras WPC."""
import base64, io, json, os
import numpy as np
from PIL import Image

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def b64(im, fmt='JPEG', q=90):
    buf = io.BytesIO()
    if fmt == 'JPEG':
        im.convert('RGB').save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
        mime = 'image/jpeg'
    else:
        im.save(buf, 'PNG', optimize=True)
        mime = 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(buf.getvalue()).decode()

CORTE = (0, 0, 621, 623)  # la foto original trae una franja blanca en el borde derecho
foto = Image.open('img/piscina.png').convert('RGB').crop(CORTE)
masc = Image.open('mascara.png').convert('RGB').crop(CORTE)
a = np.asarray(foto).astype(float)
L = a @ [0.299, 0.587, 0.114]
m = np.asarray(masc).astype(float) / 255
ref = [round(float(np.median(L[m[..., i] > 0.9])), 1) for i in range(3)]

def recorte(nombre, caja, lado=160):
    return b64(Image.open(f'img/{nombre}.png').convert('RGB').crop(caja).resize((lado, lado), Image.LANCZOS), q=86)

def muestra_mejor(nombre, s=150):
    im = Image.open(f'img/{nombre}.png').convert('RGB'); x = np.asarray(im).astype(float)
    ok = (x.max(2) < 215) & (x.max(2) > 10) & (x.std(2) < 40)
    H, W = ok.shape; best = (0, 0, 0)
    for yy in range(0, H - s, 10):
        for xx in range(0, W - s, 10):
            v = ok[yy:yy + s, xx:xx + s].mean()
            if v > best[0]: best = (v, xx, yy)
    _, xx, yy = best
    return recorte(nombre, (xx, yy, xx + s, yy + s))

sw = {
    'teca': recorte('piscina', (286, 316, 314, 344)),
    'negro': recorte('piscina', (200, 430, 240, 470)),
}
for n in ['deck-gris-claro', 'deck-topo', 'deck-grafito', 'muro-gris', 'muro-pizarra', 'muro-grafito', 'muro-caoba']:
    sw[n] = muestra_mejor(n)

sala = Image.open('img/sala-tecnica.png').convert('RGB')
sala = sala.resize((800, int(800 * sala.height / sala.width)), Image.LANCZOS)
mat_deck = Image.open('img/wpc-deck-topo.png').convert('RGB'); mat_deck.thumbnail((900, 900))
mat_muro = Image.open('img/wpc-muro-gris.png').convert('RGB'); mat_muro.thumbnail((900, 900))

datos = {
    'BASE': b64(foto, q=93), 'MASK': b64(masc, 'PNG'), 'REF': json.dumps(ref), 'SW': json.dumps(sw),
    'SALA': b64(sala, q=84), 'MATDECK': b64(mat_deck, q=84), 'MATMURO': b64(mat_muro, q=84),
}
html = open('catalogo.src.html', encoding='utf-8').read()
for k, v in datos.items():
    html = html.replace('{{' + k + '}}', v)
open('catalogo-artefacto.html', 'w', encoding='utf-8').write(html)
print('catalogo.html', len(html) // 1024, 'KB · ref', ref)

# Versión para GitHub Pages: documento completo, con el manual de marca al lado.
os.makedirs('..', exist_ok=True)
cabeza = ('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
          '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
          '<meta name="description" content="Dársena: piscinas modulares de acero. Elija el borde y el revestimiento de su piscina y véala al instante.">\n')
cuerpo = html.replace('</style>\n', '</style>\n</head>\n<body>\n', 1)
open('../index.html', 'w', encoding='utf-8').write(cabeza + cuerpo + '\n</body>\n</html>\n')
import shutil; shutil.copy('marca.html', '../marca.html')
print('pages/ listo')
