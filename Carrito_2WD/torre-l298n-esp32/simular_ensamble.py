"""simular_ensamble.py - Animacion 3D de como se instala la torre (L298N abajo, ESP32 arriba) en el carrito.
Desarrollado por Tostatronic - Ing. Jorge Alvarado

Usa las mismas piezas que se imprimen (las genera generar_torre.py en el momento) sobre el chasis medido del escaneo,
y escribe Simulacion_Ensamble.html: una pagina que se abre en cualquier navegador (visor de ../simulacion_plantilla.html).

Las tarjetas se dibujan simplificadas: el L298N con su disipador y borneras, y la placa expansora con el jack, los
headers hembra y una ESP32 DevKit de 30 pines encima.

Coordenadas de la pagina: X = a lo ancho (+ derecha), Y = hacia el FRENTE del carrito, Z = hacia arriba. El chasis se
mide con Y hacia atras, asi que todo se voltea en Y al final (si no, el carrito saldria en espejo).

Uso:  python simular_ensamble.py
"""
import base64
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Polygon

O = Path(__file__).parent
sys.path.insert(0, str(O.parent))
sys.path.insert(0, str(O))
import chasis as ch
import generar_torre as g
import vistas as v

SALIDA = O / 'Simulacion_Ensamble.html'
CX, CY = ch.EJE_CENTRO                     # la torre se dibuja respecto al barreno central del eje
Z_ESP = g.Z_REPISA + g.REPISA + g.POSTE[1]  # cara de abajo de la placa expansora

CARTON, AZUL, ROJO, VERDE = '#d2bd92', '#4477aa', '#d05050', '#3f9a5a'
PCB_ROJA, PCB_NEGRA, PCB_AZUL = '#b8322a', '#1d1f24', '#1f3f73'
ALUMINIO, ACERO, LATON, NEGRO, BORNERA, MODULO = '#c9ced6', '#b9bec6', '#d2a63c', '#2a2b30', '#2f6fd0', '#aab0b8'
NARANJA = '#e8863a'


# ---------------- geometria auxiliar (en coordenadas del chasis: Y hacia atras)
def caja(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0])
    b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    return b


def cil(p, direc, r, largo, seg=20):
    direc = np.asarray(direc, float) / np.linalg.norm(direc)
    c = trimesh.creation.cylinder(radius=r, height=largo, sections=seg)
    c.apply_translation([0, 0, largo / 2])
    c.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], direc))
    c.apply_translation(p)
    return c


def tornillo(x, y, z, hacia, largo, d=3.0, cab_d=5.5, cab_h=2.0):
    """(x, y, z) = donde asienta la cabeza; hacia = +1 si la rosca sube, -1 si baja"""
    direc = [0, 0, hacia]
    return trimesh.util.concatenate([cil([x, y, z - hacia * cab_h], direc, cab_d / 2, cab_h, 24),
                                     cil([x, y, z], direc, d / 2, largo, 16)])


def tuerca(x, y, z, ec=5.5, h=2.4):
    t = trimesh.creation.cylinder(radius=ec / np.sqrt(3), height=h, sections=6)
    t.apply_translation([x, y, z + h / 2])
    return t


def junta(*ms):
    return trimesh.util.concatenate(list(ms))


def torre(m):
    """Pasa de coordenadas de la torre (origen en el barreno central) a las del chasis."""
    m = m.copy()
    m.apply_translation([CX, CY, 0])
    return m


# ---------------- empaquetado (igual que en el dispensador): posiciones Uint16 por malla, indices Uint16/Uint32
def datos(m):
    m = m.copy()
    m.apply_scale([1, -1, 1])                       # Y hacia el frente: si no, sale en espejo
    vv = np.asarray(m.vertices, dtype=np.float64)
    i = np.asarray(m.faces, dtype=np.uint32).ravel()
    lo, hi = vv.min(0), vv.max(0)
    esc = np.maximum(hi - lo, 1e-6) / 65535.0
    q = np.round((vv - lo) / esc).astype(np.uint16)
    i32 = len(vv) > 65535
    ib = i.astype(np.uint32 if i32 else np.uint16)
    return {'v': base64.b64encode(q.tobytes()).decode(), 'o': lo.round(4).tolist(), 's': esc.tolist(),
            'i': base64.b64encode(ib.tobytes()).decode(), 'i32': i32}


piezas, PASOS = [], []


def pieza(id, mallas, aparece, kf=None, hasta=None, carcasa=False):
    """kf: [t, dx, dy, dz] en tiempo global (el paso k va de t = k a t = k + 1), dy ya con Y hacia el frente."""
    piezas.append({'id': id, 'v0': aparece, 'v1': hasta, 'kf': kf or [[aparece, 0, 0, 0]], 'carcasa': carcasa,
                   'mallas': [dict(datos(m), color=c, metal=bool(mt)) for m, c, mt in mallas]})


def entra(paso, desde, ini=0.0, fin=0.85):
    return [[paso + ini] + list(desde), [paso + fin, 0, 0, 0]]


def paso(t, d, vista, grupo, rayos=False):
    PASOS.append({'t': t, 'd': d, 'vista': vista, 'g': grupo, 'rayos': rayos})
    return len(PASOS) - 1


# ---------------- tarjetas simplificadas (coordenadas de la torre)
def l298n():
    z = g.Z_TARJETA
    w2 = g.TARJETA[0] / 2
    pcb = caja(-w2, w2, g.T_Y0, g.T_Y1, z, z + 1.6)
    disipador = junta(caja(-11.5, 11.5, g.T_Y0 + 1, g.T_Y0 + 4, z + 1.6, z + 27),            # placa al frente
                      *[caja(x - 0.8, x + 0.8, g.T_Y0 + 4, g.T_Y0 + 17, z + 1.6, z + 27) for x in np.linspace(-10.5, 10.5, 7)])
    bornes = [caja(-17, -2, g.T_Y1 - 8, g.T_Y1, z + 1.6, z + 11.6)]                         # alimentacion, atras
    for s in (-1, 1):                                                                       # motores, a los lados
        x0, x1 = sorted((s * w2, s * (w2 - 8)))
        bornes.append(caja(x0, x1, -6 + g.ATRAS, 4 + g.ATRAS, z + 1.6, z + 11.6))
    pines = caja(4, 20, g.T_Y1 - 6, g.T_Y1 - 3.5, z + 1.6, z + 10)                           # IN1..IN4 y ENA/ENB
    return [(torre(pcb), PCB_ROJA, 0), (torre(disipador), ALUMINIO, 1), (torre(junta(*bornes)), BORNERA, 0),
            (torre(pines), NEGRO, 0)]


def esp32():
    """Placa expansora vista desde arriba: jack adelante a la derecha, pestana con el apoyo a la izquierda."""
    z = Z_ESP
    x0, y0, w, h = g.E_X0, g.E_Y0, g.EW, g.EH
    pcb = caja(x0, x0 + w, y0, y0 + h, z, z + 1.6)
    jack = caja(x0 + w - 10, x0 + w + ch.ESP32['jack'], y0 + 3.5, y0 + 13.5, z + 1.6, z + 12.6)
    # headers hembra de la ESP32: 2 filas de 15 a 25.4 mm (del escaneo, ya volteado)
    xa, xb = x0 + 9.5, x0 + 45.5
    ya, yb = y0 + h / 2 - 12.7, y0 + h / 2 + 12.7
    headers = junta(*[caja(xa, xb, yy - 1.3, yy + 1.3, z + 1.6, z + 10.1) for yy in (ya, yb)])
    zd = z + 10.1
    devkit = caja(xa - 7, xb + 7, ya - 1.6, yb + 1.6, zd, zd + 1.6)
    modulo = caja(xa - 6, xa + 12, ya + 0.5, yb - 0.5, zd + 1.6, zd + 4.8)
    return ([(torre(pcb), PCB_NEGRA, 0), (torre(jack), NEGRO, 0), (torre(headers), NEGRO, 0)],
            [(torre(devkit), PCB_AZUL, 0), (torre(modulo), MODULO, 1)])


def flecha_frente():
    """Flecha naranja sobre el chasis que apunta al frente del carrito."""
    pts = [(-5, 34), (-5, 26), (-11, 26), (0, 14), (11, 26), (5, 26), (5, 34)]
    return trimesh.creation.extrude_polygon(Polygon(pts), 0.6)


# =====================================================================================================
#  ESCENA FIJA: chasis y la base del portapilas (ya impresa e instalada)
chasis = v.cruda(v.chasis_3d())
pilas = trimesh.load(O.parent / 'base-portapilas-18650' / 'base_portapilas_18650.stl')
pilas.apply_translation([ch.PILAS['centro'][0], ch.PILAS['centro'][1], 0])
pieza('chasis', [(chasis, CARTON, 0)], 0, carcasa=True)
pieza('flecha', [(flecha_frente(), NARANJA, 0)], 0)
pieza('portapilas', [(pilas, AZUL, 0)], 0)

base = torre(ch.malla(g.base()))
repisa = torre(ch.malla(g.repisa().translate([0, 0, g.Z_REPISA])))
TUERCAS_Y = [g.CHASIS_Y[0], g.CHASIS_Y[2]]

# 0. Tuercas en la base
ALTO = 55.0                                  # la base se prepara arriba del chasis y luego baja
arriba = [[0, 0, 0, ALTO], [1, 0, 0, ALTO], [1.6, 0, 0, 0]]
P = paso('Tuercas M3 en la base',
         'Antes de nada: el barreno de adelante de la fila del eje del chasis todavía trae su recorte, bótalo. '
         'Luego mete una tuerca M3 en cada hueco hexagonal de la cara de arriba de la base (adelante y atrás; '
         'el del centro es opcional). Entran a mano, quedan a ras.', 'base_arriba', 'Base')
pieza('base', [(base, ROJO, 0)], P, arriba)
for n, y in enumerate(TUERCAS_Y):
    t = torre(tuerca(0, y, g.GRUESO - ch.TUERCA_M3[1]))
    pieza(f'tuerca{n}', [(t, LATON, 1)], P,
          [[P, 0, 0, ALTO + 30], [P + 0.15 + 0.3 * n, 0, 0, ALTO + 30], [P + 0.45 + 0.3 * n, 0, 0, ALTO], [P + 1, 0, 0, ALTO],
           [P + 1.6, 0, 0, 0]])

# 1. Base al chasis
P = paso('Base de la torre al chasis',
         'Asienta la base sobre la fila de 3 barrenos del eje, con la parte ancha hacia el frente (la flecha naranja) '
         'y los escotes sobre los recortes en cruz por donde suben los cables de los motores. '
         'Desde ABAJO del chasis mete 2 tornillos M3 × 10 por los barrenos de adelante y de atrás; '
         'muerden en las tuercas que pusiste.', 'abajo', 'Base', rayos=True)
m = junta(*[torre(tornillo(0, y, -3.0, +1, 10)) for y in TUERCAS_Y])
pieza('base_m3', [(m, ACERO, 1)], P, entra(P, [0, 0, -30], 0.6, 0.95))

# 2. L298N
P = paso('Puente H L298N en sus postes',
         'El L298N va con la bornera de ALIMENTACIÓN hacia ATRÁS (hacia las pilas), las de los motores a los lados '
         'y el disipador al frente. Atorníllalo con 4 M3 × 6 en los postes. Conecta ahora los motores, la '
         'alimentación y los cables de control: con la repisa puesta ya no hay espacio para las manos.',
         'l298n', 'L298N')
pieza('l298n', l298n(), P, entra(P, [0, 0, 45], 0, 0.55))
zt = g.Z_TARJETA + 1.6
m = junta(*[torre(tornillo(x, y, zt, -1, 6, cab_h=1.8)) for x, y in g.POSTES])
pieza('l298n_m3', [(m, ACERO, 1)], P, entra(P, [0, 0, 25], 0.6, 0.95))

# 3. Repisa
P = paso('Repisa sobre las columnas',
         'Pasa los cables de control del L298N por la ventana del centro y asienta la repisa sobre las 4 columnas, '
         'con los 3 postes con barreno hacia arriba. Fíjala con 4 M3 × 10 desde arriba: la cabeza queda embutida.',
         'repisa', 'Repisa')
pieza('repisa', [(repisa, VERDE, 0)], P, entra(P, [0, 0, 60], 0, 0.55), carcasa=True)
zc = g.Z_REPISA + g.REPISA - g.CABEZA[1]
m = junta(*[torre(tornillo(x, y, zc, -1, 10, cab_h=2.0)) for x, y in g.COLUMNAS])
pieza('repisa_m3', [(m, ACERO, 1)], P, entra(P, [0, 0, 30], 0.6, 0.95))

# 4. Placa expansora
placa, devkit = esp32()
P = paso('Placa expansora de la ESP32',
         'Componentes hacia ARRIBA y el jack de corriente ADELANTE A LA DERECHA (hacia la flecha). Así la pestaña '
         'con el medio barreno queda a la izquierda, sobre el poste liso de apoyo. Fíjala con 3 M3 × 6. '
         'Si los barrenos de atrás no coinciden, la placa está girada: el jack nunca va hacia atrás.',
         'esp32', 'ESP32')
pieza('placa_esp32', placa, P, entra(P, [0, 0, 50], 0, 0.55))
ze = Z_ESP + 1.6
m = junta(*[torre(tornillo(x, y, ze, -1, 6, cab_h=1.8)) for x, y in g.ESP_POSTES])
pieza('placa_m3', [(m, ACERO, 1)], P, entra(P, [0, 0, 25], 0.6, 0.95))

# 5. ESP32
P = paso('ESP32 en sus headers',
         'Inserta la ESP32 DevKit de 30 pines en los dos headers hembra, con el pin 1 donde lo marca la serigrafía de '
         'la placa expansora. Conecta los cables de control que subieron por la ventana.', 'esp32', 'ESP32')
pieza('devkit', devkit, P, entra(P, [0, 0, 35], 0, 0.7))

# 6. Final
paso('Torre armada',
     'Revisa que el frente del chasis quede libre para los sensores y que nada toque las llantas. '
     'Usa «Ver por dentro» para ver el L298N bajo la repisa.', 'final', 'Listo')

# ---------------- camara: x, y, z = punto al que mira (Y hacia el frente), az/el en radianes, d = distancia
tx, ty = CX, -CY
VISTAS = {
    'base_arriba': dict(x=tx, y=ty, z=ALTO, az=2.35, el=0.6, d=300),
    'abajo':       dict(x=tx, y=ty, z=0, az=2.2, el=-0.5, d=380),
    'l298n':       dict(x=tx, y=ty, z=15, az=2.5, el=0.55, d=300),
    'repisa':      dict(x=tx, y=ty, z=30, az=2.35, el=0.55, d=340),
    'esp32':       dict(x=tx, y=ty, z=50, az=2.35, el=0.75, d=320),
    'final':       dict(x=tx, y=ty - 20, z=20, az=2.2, el=0.5, d=560),
}

escena = {'titulo': 'Torre L298N + ESP32 del carrito 2WD',
          'subtitulo': 'Instalación paso a paso con las mismas piezas que se imprimen '
                       '(<code>Carrito_2WD/torre-l298n-esp32/simular_ensamble.py</code>). La flecha naranja marca el frente.',
          'piezas': piezas, 'pasos': PASOS, 'VISTAS': VISTAS, 'zoom': [60, 1500]}
plantilla = (O.parent / 'simulacion_plantilla.html').read_text(encoding='utf-8')
html = plantilla.replace('/*DATOS*/null', json.dumps(escena, ensure_ascii=False, separators=(',', ':')))
html = html.replace('/*TITULO*/', escena['titulo'])
CABEZA = '<!doctype html>\n<html lang="es">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
SALIDA.write_text(CABEZA + html, encoding='utf-8', newline='\n')
print(f'{SALIDA.name}: {len(html) / 1024:.0f} KB, {len(piezas)} piezas, {len(PASOS)} pasos')
