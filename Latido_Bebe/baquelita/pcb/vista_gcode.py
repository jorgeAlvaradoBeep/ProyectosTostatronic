"""Dibuja ../cnc/LATIDO_vista.png con todas las trayectorias (vista desde el cobre) y revisa que el punto de
toque de Z0 quede lejos de cualquier corte y que nada se salga del recorrido."""
import math, os, re, sys
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
CNC = os.path.join(AQUI, '..', 'cnc')
TOQUE = (17.0, 52.0)
ESC, M = 12, 34                       # px por mm, margen
W, H = 30.7, 65.4
img = Image.new('RGB', (int(W * ESC) + 2 * M, int(H * ESC) + 2 * M), (25, 25, 25))
d = ImageDraw.Draw(img)
px = lambda x, y: (M + x * ESC, M + (H - y) * ESC)
d.rectangle([px(0, H), px(W, 0)], fill=(184, 115, 51))          # placa de cobre

colores = {'1_aislamiento': (20, 20, 20), '3_contorno': (60, 140, 255)}
dmin, xs, ys = 1e9, [], []
for nombre in sorted(os.listdir(CNC)):
    if not nombre.endswith('.nc'):
        continue
    x = y = 0.0
    z = 15.0
    for linea in open(os.path.join(CNC, nombre), encoding='utf-8'):
        if linea.startswith('('):
            continue
        g = dict(re.findall(r'([GXYZ])(-?\d+\.?\d*)', linea))
        nx, ny = float(g.get('X', x)), float(g.get('Y', y))
        z = float(g.get('Z', z))
        corte = linea.startswith('G1') and z < 0
        if 'barrenos' in nombre and corte:
            r = (1.0 if '1_0' in nombre else 1.2) / 2 * ESC
            cx, cy = px(x, y)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0))
            dmin = min(dmin, math.hypot(x - TOQUE[0], y - TOQUE[1]))
            xs.append(x); ys.append(y)
        elif corte and ('X' in g or 'Y' in g):
            clave = next(k for k in colores if k in nombre)
            d.line([px(x, y), px(nx, ny)], fill=colores[clave], width=3 if 'aislamiento' in nombre else 1)
            for t in range(11):
                dmin = min(dmin, math.hypot(x + (nx - x) * t / 10 - TOQUE[0], y + (ny - y) * t / 10 - TOQUE[1]))
            xs += [x, nx]; ys += [y, ny]
        x, y = nx, ny
cx, cy = px(*TOQUE)
d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=(255, 255, 0), width=3)
d.text((cx + 9, cy - 7), 'Z0', fill=(255, 255, 0))
d.text((M, 4), 'LATIDO v1 - vista desde el cobre', fill=(230, 230, 230))
d.text((M, 16), 'amarillo: toque de Z0', fill=(230, 230, 230))
img.save(os.path.join(CNC, 'LATIDO_vista.png'))
print(f'corte mas cercano al toque de Z0: {dmin:.2f} mm')
print(f'cortes de X {min(xs):.2f} a {max(xs):.2f} y de Y {min(ys):.2f} a {max(ys):.2f} mm')
if dmin < 4.0:
    sys.exit('el toque de Z0 queda a menos de 4 mm de un corte')
