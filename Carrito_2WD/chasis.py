"""chasis.py - Base del carrito de 2 llantas: medidas del chasis y de lo que va montado encima.
Desarrollado por Tostatronic - Ing. Jorge Alvarado

Es el modulo comun de todos los aditamentos del carrito. Cada pieza (base-portapilas-18650, base-l298n, ...)
importa de aqui la posicion de los orificios del chasis y el lugar que ocupan las demas, para no encimarse.

Coordenadas del chasis, viendolo DESDE ARRIBA: x = desde el eje (+ a la derecha), y = desde la orilla del frente
(el lado ancho) hacia atras. Los orificios salen de chasis_datos.json, medido del escaneo 1:1 a 300 dpi que esta en
referencia/Escaneo_Chasis_1a1.pdf (precision aprox. +-0.3 mm: los barrenos del chasis son de 4 mm, asi que un M3
todavia tiene juego).

Requiere: numpy, manifold3d, trimesh, matplotlib
"""
import json
from pathlib import Path
import numpy as np
import manifold3d as md
import trimesh

AQUI = Path(__file__).parent
M = md.Manifold
DATOS = json.loads((AQUI / 'chasis_datos.json').read_text(encoding='utf-8'))
CONTORNO = np.array(DATOS['contorno'])
ORIFICIOS = DATOS['orificios']

# ============================================================
#  ORIFICIOS DEL CHASIS QUE SE USAN  (x, y)
# ============================================================
# Fila de 3 barrenos de 4 mm sobre el eje, entre los dos recortes en cruz por donde suben los cables de los motores
EJE_FRENTE = (-0.2, 65.4)      # OJO: en el escaneo todavia traia el recorte puesto; hay que botarlo
EJE_CENTRO = (-0.2, 80.9)
EJE_ATRAS = (-0.3, 95.9)
CRUZ = (22.8, 80.6, 15.4, 21.1)                # recortes en cruz: |x| del centro, y del centro, ancho, largo
# Ranuras de 14.4 x 4.9 para el portapilas (centros a 38.7 mm; los tornillos de la base van a 33)
RANURA_PILAS = (-0.5, 150.7)                   # punto medio entre las dos ranuras
# Para la placa de la ESP32 (pendiente): dos pares de barrenos que forman un rectangulo de 51 x 39 mm
PAR_FRENTE = ((-25.4, 18.8), (25.6, 18.6))
PAR_MEDIO = ((-25.3, 57.7), (25.1, 57.6))

# ============================================================
#  LO QUE VA MONTADO  (medidas de las tarjetas: CONFIRMALAS CON VERNIER)
# ============================================================
# Base del portapilas 2 x 18650, YA IMPRESA (base-portapilas-18650/base_portapilas_18650.stl): placa de
# 40 x 76 x 5.5 con 2 tuercas M3 atrapadas a 33 mm (tornillos desde abajo del chasis, por las ranuras) y
# 2 pilotos de 2.8 mm a 19.5 mm para el portapilas. Va con el lado largo a lo largo del carrito.
PILAS = dict(centro=RANURA_PILAS, tam=(40.0, 76.0), alto=5.5, tornillos=33.0, pilotos=19.5)
# Las dos tarjetas estan medidas del escaneo 1:1 de su cara de abajo (referencia/Escaneo L298  y Base.pdf).
# Puente H L298N: 43.2 x 43.0. Barrenos de 3 mm: 37.6 entre centros a lo ancho (de bornera de motor a bornera de
# motor) y 37.0 a lo largo (de la bornera de alimentacion al lado contrario).
L298N = dict(tam=(43.2, 43.0), barrenos=(37.6, 37.0))
# Placa expansora de la ESP32 de 30 pines: 69 x 53.5 con la pestana; el jack de corriente sobresale 3.9 mm mas.
# Barrenos de 3.5 mm VISTOS DESDE ABAJO, con el jack a la derecha: (x, y) desde la esquina de arriba a la izquierda.
# El de la pestana de arriba salio en sombra (+-0.5 mm): ese va con poste de apoyo, sin tornillo.
ESP32 = dict(tam=(69.0, 53.5), jack=3.9,
             barrenos=((2.4, 46.0), (54.7, 2.9), (55.9, 51.6)), apoyo=(2.4, 18.0))

# --- tornilleria (las mismas holguras de la base del portapilas, que ya se imprimio)
M3_PASO = 3.4                  # barreno de paso
M3_PILOTO = 2.8                # el tornillo M3 hace su propia rosca en el plastico
TUERCA_M3 = (5.9, 2.6)         # hueco de la tuerca M3 (5.5 entre caras x 2.4 de alto): entre caras, alto


# ============================================================
#  GEOMETRIA
# ============================================================
def caja(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cil(x, y, r, z0, z1, seg=96):
    return M.cylinder(z1 - z0, r, r, seg).translate([x, y, z0])


def redondeado(x0, y0, x1, y1, r, z0, z1, n=16):
    """Caja con las 4 esquinas redondeadas."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, n)):
            pts.append([cx + r * np.cos(a), cy + r * np.sin(a)])
    return M.extrude(md.CrossSection([pts]), z1 - z0).translate([0, 0, z0])


def hexa(x, y, z0, z1, entre_caras=TUERCA_M3[0]):
    """Hueco hexagonal de tuerca, con dos caras paralelas al eje X."""
    return M.cylinder(z1 - z0, entre_caras / np.sqrt(3), entre_caras / np.sqrt(3), 6).translate([x, y, z0])


def malla(m):
    g = m.to_mesh()
    t = trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=True)
    assert t.is_watertight, 'la malla no cerro'
    return t


# ============================================================
#  VISTA DE ACOMODO
# ============================================================
def dibujar_chasis(ax):
    """Dibuja el chasis visto desde arriba (frente hacia arriba de la figura)."""
    from matplotlib.patches import Circle, Rectangle, Polygon
    ax.add_patch(Polygon(CONTORNO, closed=True, fc='#d9c7a3', ec='#6b5a3a', lw=1.0))
    for o in ORIFICIOS:
        if 'd' in o:
            ax.add_patch(Circle((o['x'], o['y']), o['d'] / 2, fc='white', ec='#6b5a3a', lw=0.6))
        else:
            ax.add_patch(Polygon(o['pts'], closed=True, fc='white', ec='#6b5a3a', lw=0.6))
    ax.set_aspect('equal')
    ax.set_xlim(-82, 82)
    ax.set_ylim(DATOS['largo'] + 4, -4)
    ax.set_xlabel('x (mm)')
    ax.set_ylabel('y desde el frente (mm)')
