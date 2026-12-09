# Fuentes del sitio Dársena

Regenera `../index.html` (catálogo) y `../marca.html` (manual de marca).

    python3 -m venv .venv && .venv/bin/pip install pillow numpy
    .venv/bin/python mascaras.py     # sólo si cambia img/piscina.png: regenera mascara.png
    .venv/bin/python construir.py    # arma ../index.html y copia marca.html

- `catalogo.src.html`: plantilla del catálogo; `construir.py` incrusta fotos, máscara y muestras.
- `mascara.png`: canales R = borde y terraza, G = revestimiento exterior, B = puerta.
- `marca.html`: manual de marca, se edita directo.
