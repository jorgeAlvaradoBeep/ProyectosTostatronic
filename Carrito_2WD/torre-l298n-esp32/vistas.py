"""vistas.py - Imagenes de referencia de la torre (L298N abajo, ESP32 arriba).
Desarrollado por Tostatronic - Ing. Jorge Alvarado

  Vista_Piezas.png   las dos piezas como se imprimen
  Vista_Montaje.png  la torre armada sobre el chasis, junto a la base del portapilas (ya impresa)
  Vista_Costado.png  de lado y de frente, para ver alturas

Las tarjetas se dibujan transparentes y simplificadas (el L298N con un bloque del tamano tipico de su disipador).

Uso:  python vistas.py   (despues de generar_torre.py)
"""
import sys
from pathlib import Path
import numpy as np
import manifold3d as md
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import chasis as ch
import generar_torre as g
from render import render

O = Path(__file__).parent
ROJO, VERDE, AZUL, CARTON, TARJ = '#d05050', '#3f9a5a', '#4477aa', '#d2bd92', '#20252b'


def panel(ax, piezas, elev, azim, titulo, ancho=900):
    ax.imshow(render(piezas, elev, azim, ancho))
    ax.set_axis_off()
    ax.set_title(titulo, fontsize=11)


def l298n():
    """Tarjeta del L298N con un bloque del tamano tipico del disipador (23 x 16 x 25), del lado del frente."""
    z = g.Z_TARJETA
    p = ch.caja(-g.TARJETA[0] / 2, g.TARJETA[0] / 2, g.T_Y0, g.T_Y1, z, z + 1.6)
    for x, y in g.POSTES:
        p -= ch.cil(x, y, 1.5, z - 1, z + 3)
    p += ch.caja(-11.5, 11.5, g.T_Y0 + 1, g.T_Y0 + 17, z + 1.6, z + 27)
    p += ch.caja(-17, -2, g.T_Y1 - 8, g.T_Y1, z + 1.6, z + 11.6)          # bornera de alimentacion
    for s in (-1, 1):                                                       # borneras de los motores
        x0, x1 = sorted((s * g.TARJETA[0] / 2, s * (g.TARJETA[0] / 2 - 8)))
        p += ch.caja(x0, x1, -6 + g.ATRAS, 4 + g.ATRAS, z + 1.6, z + 11.6)
    return p


def esp32():
    """Placa expansora (solo el laminado y el jack)."""
    z = g.Z_REPISA + g.REPISA + g.POSTE[1]
    p = ch.caja(g.E_X0, g.E_X0 + g.EW, g.E_Y0, g.E_Y0 + g.EH, z, z + 1.6)
    for x, y in g.ESP_POSTES + [g.ESP_APOYO]:
        p -= ch.cil(x, y, 1.6, z - 1, z + 3)
    p += ch.caja(g.E_X0 + g.EW - 10, g.E_X0 + g.EW + ch.ESP32['jack'], g.E_Y0 + 3, g.E_Y0 + 12, z + 1.6, z + 12.6)
    return p


def chasis_3d(grueso=3.0):
    sec = md.CrossSection([ch.CONTORNO.tolist()])
    if sec.area() <= 0:                                # el contorno venia en el otro sentido
        sec = md.CrossSection([ch.CONTORNO[::-1].tolist()])
    for o in ch.ORIFICIOS:
        if 'd' in o:
            sec -= md.CrossSection.circle(o['d'] / 2, 24).translate([o['x'], o['y']])
        else:
            h = md.CrossSection([o['pts']])
            sec -= h if h.area() > 0 else md.CrossSection([o['pts'][::-1]])
    return ch.M.extrude(sec, grueso).translate([0, 0, -grueso])


def cruda(m):
    """Malla solo para dibujar (no hace falta que cierre)."""
    q = m.to_mesh()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)


def espejo(t):
    """El chasis se mide con Y hacia atras: se voltea para que la figura no salga en espejo."""
    t = t.copy()
    t.apply_scale([1, -1, 1])
    return t


def armado(con_chasis=True, con_tarjetas=True):
    cx, cy = ch.EJE_CENTRO
    en = lambda m: espejo(cruda(m.translate([cx, cy, 0])))
    piezas = []
    if con_chasis:
        pilas = trimesh.load(O.parent / 'base-portapilas-18650' / 'base_portapilas_18650.stl')
        pilas.apply_translation([ch.PILAS['centro'][0], ch.PILAS['centro'][1], 0])
        piezas += [(espejo(cruda(chasis_3d())), CARTON), (espejo(pilas), AZUL)]
    piezas += [(en(g.base()), ROJO), (en(g.repisa().translate([0, 0, g.Z_REPISA])), VERDE)]
    if con_tarjetas:
        piezas += [(en(l298n()), TARJ, 0.45), (en(esp32()), TARJ, 0.45)]
    return piezas


def vista_piezas():
    fig, ax = plt.subplots(1, 3, figsize=(17, 6.5), layout='constrained')
    panel(ax[0], [(espejo(cruda(g.base())), ROJO)], 30, -55, 'torre_base: 4 postes para el L298N y 4 columnas\n(el frente del carrito queda al fondo a la derecha)')
    panel(ax[1], [(espejo(cruda(g.repisa())), VERDE)], 40, -55, 'torre_repisa: 3 postes con tornillo y 1 de apoyo\npara la placa de la ESP32')
    panel(ax[2], armado(False), 22, -55, 'Armadas, con las tarjetas (transparentes)')
    fig.savefig(O / 'Vista_Piezas.png', dpi=100)


def vista_montaje():
    piezas = armado()
    fig, ax = plt.subplots(1, 2, figsize=(17, 9), gridspec_kw=dict(width_ratios=[1.35, 1]), layout='constrained')
    panel(ax[0], piezas, 30, -125, 'Montaje: rojo = base de la torre, verde = repisa, azul = base del portapilas (ya impresa)', 1200)
    panel(ax[1], piezas, 90, -90, 'Desde arriba (frente del carrito arriba)', 800)
    fig.savefig(O / 'Vista_Montaje.png', dpi=100)


def vista_costado():
    piezas = armado()
    fig, ax = plt.subplots(2, 1, figsize=(15, 9), layout='constrained')
    panel(ax[0], piezas, 0, 0, f'De lado, desde la derecha (frente del carrito a la derecha). L298N a {g.Z_TARJETA:g} mm del chasis, '
          f'repisa a {g.Z_REPISA:g}, placa de la ESP32 a {g.Z_REPISA + g.REPISA + g.POSTE[1]:g}', 1400)
    panel(ax[1], piezas, 0, 90, 'De frente', 1000)
    fig.savefig(O / 'Vista_Costado.png', dpi=100)


if __name__ == '__main__':
    vista_piezas()
    vista_montaje()
    vista_costado()
    print('listo')
