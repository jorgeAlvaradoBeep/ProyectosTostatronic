"""generar_torre.py - Torre para el carrito de 2 llantas: el puente H L298N abajo y la ESP32 (con su placa expansora) arriba.
Desarrollado por Tostatronic - Ing. Jorge Alvarado

Deja libre todo el frente del chasis para los sensores. Son DOS piezas; la base del portapilas no se toca.

  torre_base.stl    Placa en "I" (para dejar libres los recortes en cruz por donde suben los cables de los motores)
                    con 4 postes para el L298N y 4 columnas para la repisa.
                    - Al chasis: 2 tornillos M3 x 10 DESDE ABAJO por la fila de barrenos del eje, con TUERCA M3 en los
                      huecos hexagonales (abiertos por arriba: se meten a mano, sin pausa). El del centro es opcional.
                      El barreno de adelante del chasis trae todavia su recorte: hay que botarlo.
                    - L298N: 4 tornillos M3 x 6 en los postes. Va con la BORNERA DE ALIMENTACION HACIA ATRAS (hacia las
                      pilas) y las de los motores a los lados; el disipador queda hacia el frente.
  torre_repisa.stl  Marco de 4 mm que se atornilla sobre las columnas (4 tornillos M3 x 10, con la cabeza embutida) y
                    carga la placa expansora: 3 postes con tornillo M3 x 6 y uno liso de apoyo. La ventana del centro
                    ventila el disipador y deja subir los cables del L298N a la ESP32. El jack y los USB quedan a la
                    DERECHA del carrito (viendolo desde arriba con el frente hacia adelante).

Orden de armado: tuercas y base al chasis -> L298N y sus cables -> repisa -> placa de la ESP32.

Coordenadas: origen en el barreno CENTRAL del eje del chasis, X = a lo ancho (+ derecha), Y = hacia atras del carrito.

Uso:  python generar_torre.py   -> los 2 STL, Vista_Acomodo.png y validacion_torre.json     (luego: python vistas.py)
"""
import json
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, RegularPolygon, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import chasis as ch
from chasis import M, caja, cil, redondeado, hexa

O = Path(__file__).parent

# ============================================================
#  BASE Y L298N
# ============================================================
TARJETA = ch.L298N['tam']              # 43.2 x 43.0
BARRENOS = ch.L298N['barrenos']        # 37.6 a lo ancho x 37.0 a lo largo, entre centros
ATRAS = -1.0                           # centro de la tarjeta respecto al barreno central del chasis (- = hacia el frente):
                                       # deja lugar atras para las columnas, antes de la base del portapilas
GRUESO = 4.5                           # placa: 1.9 de piso + 2.6 de tuerca
POSTE = (7.0, 4.0)                     # postes de las tarjetas: diametro, alto (libra soldaduras y puntas de tornillo)
R_ESQ = 2.0
CHASIS_Y = [ch.EJE_FRENTE[1] - ch.EJE_CENTRO[1], 0.0, ch.EJE_ATRAS[1] - ch.EJE_CENTRO[1]]   # tornillos al chasis
ALMA = 14.0                            # medio ancho de la parte central de la "I"
ANCHO_FRENTE = TARJETA[0] / 2 + 2.0    # medio ancho de la barra del frente
ANCHO_ATRAS = 26.0                     # medio ancho de la de atras (las ranuras de los soportes de motor empiezan en 28)
HOLGURA_CRUZ = 0.2

# ============================================================
#  COLUMNAS Y REPISA
# ============================================================
ALTO_LIBRE = 32.0                      # de la cara de abajo del L298N a la repisa: el modulo mide ~27 con disipador
                                       # (CONFIRMALO CON VERNIER) y arriba van los conectores dupont
COL_R = 4.0                            # columnas de 8 mm
COL_FALDA = (6.0, 3.0)                 # ensanche al pie: radio, alto (queda por debajo de la tarjeta)
COL_HOLGURA = 1.0                      # entre la columna y la orilla de la tarjeta
COL_X_FRENTE = 17.0                    # lado del disipador
COL_X_ATRAS = 20.5                     # mas abiertas: entre ellas sale el cable de la bornera de alimentacion
PILOTO_FONDO = 12.0
REPISA = 4.0                           # grueso de la repisa
CABEZA = (6.6, 2.2)                    # caja para la cabeza del tornillo de la columna: diametro, fondo
ESP_X = 8.0                            # la placa de la ESP32 va recorrida a la derecha, para que sus postes no caigan
                                       # sobre las columnas y los USB queden a la orilla
ORILLA = 1.0                           # lo que sobresale la repisa alrededor de la placa
VENTANA = (-14.0, 22.0, -19.0, 17.0)   # x0, x1, y0, y1

POSTES = [(sx * BARRENOS[0] / 2, ATRAS + sy * BARRENOS[1] / 2) for sx in (-1, 1) for sy in (-1, 1)]
T_Y0, T_Y1 = ATRAS - TARJETA[1] / 2, ATRAS + TARJETA[1] / 2                  # la tarjeta del L298N en Y
COL_YF = T_Y0 - COL_HOLGURA - COL_R
COL_YA = T_Y1 + COL_HOLGURA + COL_R
COLUMNAS = [(-COL_X_FRENTE, COL_YF), (COL_X_FRENTE, COL_YF), (-COL_X_ATRAS, COL_YA), (COL_X_ATRAS, COL_YA)]
Y0, Y1 = COL_YF - COL_FALDA[0] - 0.4, COL_YA + COL_R + 0.4                       # la placa de la base en Y
CRUZ_Y0 = ch.CRUZ[1] - ch.CRUZ[3] / 2 - ch.EJE_CENTRO[1] - HOLGURA_CRUZ      # recortes en cruz, desde el origen
CRUZ_Y1 = ch.CRUZ[1] + ch.CRUZ[3] / 2 - ch.EJE_CENTRO[1] + HOLGURA_CRUZ
LIBRES = [(x - ch.EJE_CENTRO[0], y - ch.EJE_CENTRO[1]) for x, y in ch.PAR_MEDIO]   # barrenos del chasis que no se tapan
Z_TARJETA = GRUESO + POSTE[1]          # cara de abajo del L298N
Z_REPISA = Z_TARJETA + ALTO_LIBRE      # cara de abajo de la repisa

# placa de la ESP32 vista DESDE ARRIBA con el jack a la derecha (el escaneo es por abajo: se voltea en Y)
EW, EH = ch.ESP32['tam']
ESP_Y = (COL_YF + COL_YA) / 2
E_X0, E_Y0 = ESP_X - EW / 2, ESP_Y - EH / 2


def _esp(p):
    return (E_X0 + p[0], E_Y0 + EH - p[1])


ESP_POSTES = [_esp(p) for p in ch.ESP32['barrenos']]
ESP_APOYO = _esp(ch.ESP32['apoyo'])
R_X0, R_X1 = min(E_X0 - ORILLA, -COL_X_ATRAS - COL_R - 1.5), E_X0 + EW + ORILLA    # la repisa
R_Y0, R_Y1 = min(COL_YF - COL_R - 0.5, E_Y0 - ORILLA), max(COL_YA + COL_R + 0.5, E_Y0 + EH + ORILLA)


# ============================================================
#  PIEZAS
# ============================================================
def base():
    p = redondeado(-ANCHO_FRENTE, Y0, ANCHO_FRENTE, CRUZ_Y0, R_ESQ, 0, GRUESO)
    p += redondeado(-ANCHO_ATRAS, CRUZ_Y1, ANCHO_ATRAS, Y1, R_ESQ, 0, GRUESO)
    p += caja(-ALMA, ALMA, CRUZ_Y0 - R_ESQ, CRUZ_Y1 + R_ESQ, 0, GRUESO)
    for x, y in LIBRES:                                            # paso para la cabeza de un tornillo en esos barrenos
        p -= cil(x, y, 3.2, -1, GRUESO + 1)
    for x, y in POSTES:
        p += cil(x, y, POSTE[0] / 2, GRUESO - 0.01, Z_TARJETA)
    limite = caja(-ANCHO_ATRAS + 0.3, ANCHO_ATRAS - 0.3, Y0 + 0.3, Y1 - 0.3, 0, Z_REPISA + 1)   # la falda no se sale de la placa
    for x, y in COLUMNAS:
        falda = M.cylinder(COL_FALDA[1], COL_FALDA[0], COL_R, 64).translate([x, y, GRUESO - 0.01])
        p += (falda + cil(x, y, COL_R, GRUESO - 0.01, Z_REPISA, 64)) ^ limite
    for x, y in POSTES:
        p -= cil(x, y, ch.M3_PILOTO / 2, -1, Z_TARJETA + 1)
    for x, y in COLUMNAS:
        p -= cil(x, y, ch.M3_PILOTO / 2, Z_REPISA - PILOTO_FONDO, Z_REPISA + 1)
    for y in CHASIS_Y:
        p -= cil(0, y, ch.M3_PASO / 2, -1, GRUESO + 1)
        p -= hexa(0, y, GRUESO - ch.TUERCA_M3[1], GRUESO + 1)
    return p


def repisa():
    """Se imprime como esta: cara de abajo a la cama, postes hacia arriba."""
    p = redondeado(R_X0, R_Y0, R_X1, R_Y1, 3.0, 0, REPISA)
    p -= redondeado(VENTANA[0], VENTANA[2], VENTANA[1], VENTANA[3], 3.0, -1, REPISA + 1)
    for x, y in ESP_POSTES + [ESP_APOYO]:
        p += cil(x, y, POSTE[0] / 2, REPISA - 0.01, REPISA + POSTE[1])
    for x, y in ESP_POSTES:
        p -= cil(x, y, ch.M3_PILOTO / 2, -1, REPISA + POSTE[1] + 1)
    for x, y in COLUMNAS:
        p -= cil(x, y, ch.M3_PASO / 2, -1, REPISA + 1)
        p -= cil(x, y, CABEZA[0] / 2, REPISA - CABEZA[1], REPISA + 1)
    return p


# ============================================================
#  REVISION
# ============================================================
def revisar():
    """Cosas que no se pueden encimar."""
    d = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
    r_hex = ch.TUERCA_M3[0] / 3 ** 0.5
    assert CHASIS_Y[0] - r_hex - Y0 >= 1.2 and Y1 - CHASIS_Y[2] - r_hex >= 1.2, 'una tuerca queda muy a la orilla'
    for x, y in POSTES:
        assert y + POSTE[0] / 2 <= CRUZ_Y0 + 1e-6 or y - POSTE[0] / 2 >= CRUZ_Y1 - 1e-6, 'un poste cae en el escote'
        assert min(d((x, y), (0, c)) for c in CHASIS_Y) > POSTE[0] / 2 + r_hex, 'un poste cae sobre una tuerca'
    for c in COLUMNAS:
        assert not (CRUZ_Y0 < c[1] < CRUZ_Y1), 'una columna cae en el escote'
        assert min(d(c, (0, y)) for y in CHASIS_Y) > COL_FALDA[0] + r_hex, 'una columna cae sobre una tuerca'
        assert min(d(c, q) for q in ESP_POSTES + [ESP_APOYO]) > POSTE[0] / 2 + CABEZA[0] / 2 + 0.8, \
            'un poste de la ESP32 cae sobre el tornillo de una columna'
        assert R_X0 + COL_R <= c[0] <= R_X1 - COL_R and R_Y0 + COL_R <= c[1] <= R_Y1 - COL_R, 'columna fuera de la repisa'
        assert not (VENTANA[0] - COL_R < c[0] < VENTANA[1] + COL_R and VENTANA[2] - COL_R < c[1] < VENTANA[3] + COL_R), \
            'una columna cae en la ventana'
    for q in ESP_POSTES + [ESP_APOYO]:
        assert not (VENTANA[0] - 4 < q[0] < VENTANA[1] + 4 and VENTANA[2] - 4 < q[1] < VENTANA[3] + 4), 'poste en la ventana'
    assert ANCHO_ATRAS <= 28 - 1.5, 'la barra de atras llega a las ranuras de los soportes de motor'
    cy = ch.EJE_CENTRO[1]
    pilas0 = ch.PILAS['centro'][1] - ch.PILAS['tam'][1] / 2
    assert Y1 + cy < pilas0 - 1.0, 'choca con la base del portapilas'
    medio_chasis = 48.0                                             # medio ancho del cuerpo del chasis
    assert R_X1 + ch.ESP32['jack'] - ORILLA <= medio_chasis, 'el jack se sale del chasis'
    return dict(base_en_chasis_y=[round(Y0 + cy, 1), round(Y1 + cy, 1)],
                separacion_con_portapilas=round(pilas0 - (Y1 + cy), 1),
                libre_al_frente_mm=round(min(Y0, R_Y0) + cy, 1),
                alturas_sobre_el_chasis=dict(l298n_cara_de_abajo=Z_TARJETA, tope_para_el_modulo=Z_REPISA,
                                             repisa_arriba=Z_REPISA + REPISA,
                                             placa_esp32_cara_de_abajo=Z_REPISA + REPISA + POSTE[1]),
                alto_libre_para_el_l298n=ALTO_LIBRE,
                repisa_mm=[round(R_X1 - R_X0, 1), round(R_Y1 - R_Y0, 1), REPISA],
                columnas=[[round(v, 2) for v in c] for c in COLUMNAS],
                postes_l298n=[[round(v, 2) for v in c] for c in POSTES],
                postes_esp32=[[round(v, 2) for v in c] for c in ESP_POSTES], apoyo_esp32=[round(v, 2) for v in ESP_APOYO])


# ============================================================
#  VISTA DE ACOMODO (2D)
# ============================================================
def _base_2d(ax, dx=0.0, dy=0.0, **kw):
    for x0, y0, x1, y1 in ((-ANCHO_FRENTE, Y0, ANCHO_FRENTE, CRUZ_Y0), (-ANCHO_ATRAS, CRUZ_Y1, ANCHO_ATRAS, Y1),
                           (-ALMA, CRUZ_Y0 - 0.5, ALMA, CRUZ_Y1 + 0.5)):
        ax.add_patch(Rectangle((dx + x0, dy + y0), x1 - x0, y1 - y0, **kw))


def vista(datos):
    fig, ax = plt.subplots(1, 3, figsize=(21, 10), gridspec_kw=dict(width_ratios=[1.15, 0.8, 1]))
    a1, a2, a3 = ax
    # --- acomodo en el chasis
    ch.dibujar_chasis(a1)
    cx, cy = ch.EJE_CENTRO
    px, py = ch.PILAS['centro']
    w, h = ch.PILAS['tam']
    a1.add_patch(Rectangle((px - w / 2, py - h / 2), w, h, fc='#4477aa', ec='k', alpha=0.55))
    a1.text(px, py, 'base del portapilas\n2 x 18650\n(ya impresa)', ha='center', va='center', fontsize=9)
    _base_2d(a1, cx, cy, fc='#cc4444', ec='none', alpha=0.55)
    a1.add_patch(Rectangle((cx + R_X0, cy + R_Y0), R_X1 - R_X0, R_Y1 - R_Y0, fc='#44aa66', ec='k', alpha=0.30))
    a1.add_patch(Rectangle((cx + E_X0, cy + E_Y0), EW, EH, fill=False, ec='k', ls='--'))
    a1.add_patch(Rectangle((cx + E_X0 + EW, cy + E_Y0 + 3), ch.ESP32['jack'], 12, fc='#333333', ec='k'))
    a1.text(cx + ESP_X, cy + ESP_Y - 8, 'arriba: ESP32 + placa expansora', ha='center', fontsize=9, weight='bold')
    a1.text(cx, cy + ATRAS + 9, 'abajo: L298N', ha='center', fontsize=9, weight='bold')
    for y in (CHASIS_Y[0], CHASIS_Y[2]):
        a1.add_patch(Circle((cx, cy + y), 1.7, fc='k'))
    for s in (-1, 1):
        a1.add_patch(Circle((px + s * ch.PILAS['tornillos'] / 2, py), 1.7, fc='k'))
    a1.set_title('Acomodo sobre el chasis, visto desde arriba (frente arriba)\n'
                 'rojo = base de la torre, verde = repisa, puntos negros = tornillos M3 al chasis')
    # --- la base
    _base_2d(a2, fc='#e8b0b0', ec='k')
    for x, y in POSTES:
        a2.add_patch(Circle((x, y), POSTE[0] / 2, fc='#b05050', ec='k'))
        a2.add_patch(Circle((x, y), ch.M3_PILOTO / 2, fc='white', ec='k'))
    for x, y in COLUMNAS:
        a2.add_patch(Circle((x, y), COL_R, fc='#703030', ec='k'))
        a2.add_patch(Circle((x, y), ch.M3_PILOTO / 2, fc='white', ec='k'))
    for i, y in enumerate(CHASIS_Y):
        a2.add_patch(RegularPolygon((0, y), 6, radius=ch.TUERCA_M3[0] / 3 ** 0.5, orientation=np.pi / 6, fc='#dddddd', ec='k'))
        a2.add_patch(Circle((0, y), ch.M3_PASO / 2, fc='white', ec='k'))
        a2.text(4.5, y, ('tuerca M3', 'tuerca M3\n(opcional)', 'tuerca M3')[i], va='center', fontsize=7)
    a2.add_patch(Rectangle((-TARJETA[0] / 2, T_Y0), *TARJETA, fill=False, ec='k', ls='--'))
    a2.text(0, T_Y0 + 4.5, 'disipador', ha='center', fontsize=8, style='italic')
    a2.text(0, T_Y1 - 3, 'bornera de alimentacion', ha='center', fontsize=8, style='italic')
    a2.text(0, Y1 + 5, f'postes del L298N a {BARRENOS[0]:g} x {BARRENOS[1]:g}; columnas de {2 * COL_R:g} mm,\n'
                       f'{Z_REPISA - GRUESO:g} de alto sobre la placa de {GRUESO:g}', ha='center', va='top', fontsize=9)
    a2.set_xlim(-ANCHO_ATRAS - 5, ANCHO_ATRAS + 5)
    a2.set_ylim(Y1 + 13, Y0 - 5)
    a2.set_aspect('equal')
    a2.set_title('torre_base desde arriba (frente arriba)\nlinea punteada = L298N; circulos oscuros = columnas')
    # --- la repisa
    a3.add_patch(Rectangle((R_X0, R_Y0), R_X1 - R_X0, R_Y1 - R_Y0, fc='#b9d8bf', ec='k'))
    a3.add_patch(Rectangle((VENTANA[0], VENTANA[2]), VENTANA[1] - VENTANA[0], VENTANA[3] - VENTANA[2], fc='white', ec='k'))
    for x, y in COLUMNAS:
        a3.add_patch(Circle((x, y), CABEZA[0] / 2, fc='#dddddd', ec='k'))
        a3.add_patch(Circle((x, y), ch.M3_PASO / 2, fc='white', ec='k'))
    for x, y in ESP_POSTES:
        a3.add_patch(Circle((x, y), POSTE[0] / 2, fc='#2a7a3a', ec='k'))
        a3.add_patch(Circle((x, y), ch.M3_PILOTO / 2, fc='white', ec='k'))
    a3.add_patch(Circle(ESP_APOYO, POSTE[0] / 2, fc='#2a7a3a', ec='k'))
    a3.text(ESP_APOYO[0] + 5, ESP_APOYO[1], 'apoyo liso', va='center', fontsize=8)
    a3.add_patch(Rectangle((E_X0, E_Y0), EW, EH, fill=False, ec='k', ls='--'))
    a3.add_patch(Rectangle((E_X0 + EW, E_Y0 + 3), ch.ESP32['jack'], 12, fc='#333333', ec='k'))
    a3.text(E_X0 + EW + 1, E_Y0 + 20, 'jack y USB', rotation=90, va='top', fontsize=8)
    a3.text((R_X0 + R_X1) / 2, R_Y1 + 3, f'{R_X1 - R_X0:g} x {R_Y1 - R_Y0:g} x {REPISA:g}; postes de {POSTE[1]:g}\n'
            'circulos grises = tornillos a las columnas (cabeza embutida)', ha='center', va='top', fontsize=9)
    a3.set_xlim(R_X0 - 4, R_X1 + 8)
    a3.set_ylim(R_Y1 + 11, R_Y0 - 4)
    a3.set_aspect('equal')
    a3.set_title('torre_repisa desde arriba (frente arriba)\nlinea punteada = placa expansora de la ESP32')
    fig.tight_layout()
    fig.savefig(O / 'Vista_Acomodo.png', dpi=100)


if __name__ == '__main__':
    datos = revisar()
    for nombre, pieza in (('torre_base', base()), ('torre_repisa', repisa())):
        t = ch.malla(pieza)
        t.export(O / f'{nombre}.stl')
        datos[nombre] = dict(caja_mm=[round(float(v), 2) for v in t.extents],
                             gramos_pla_macizo=round(float(t.volume) / 1000 * 1.24, 1))
    (O / 'validacion_torre.json').write_text(json.dumps(datos, indent=1), encoding='utf-8')
    vista(datos)
    print(json.dumps(datos, indent=1))
