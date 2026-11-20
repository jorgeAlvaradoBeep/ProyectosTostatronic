"""generar_carcasa.py - Carcasa de "Latido" para imprimir en 3D.
Desarrollado por Tostatronic - Ing. Jorge Alvarado

Torre de 59 x 96 x 49 mm que se para sola. Al frente: la pantalla redonda arriba y la bocina abajo, detras de
una rejilla en forma de corazon; cada una se aprieta por atras con un puente. En la tapa trasera van el holder
de la 18650 (parado, a la izquierda, dentro de su marco) y, a la derecha, la BAQUELITA (Proyectos CNC, Proyecto 7)
con la ESP32-C3 Super Mini y el MAX98357A enchufados en HEADERS HEMBRA y el TP4056 soldado directo; se atornilla
con 2 M3 sobre sus postes. Los dos USB-C (carga arriba de la bocina, ESP32 a la altura de la pantalla) salen por el costado derecho.
Todo el interior es la caja acustica.

Version 3 (headers): respecto a la primera, la caja es 8 mm mas profunda (los modulos quedan 11 mm sobre la placa y
tienen que librar las cabezas de los tornillos de los puentes), cambian las ventanas de los USB y el switch se
recorre 3 mm. HAY QUE REIMPRIMIR FRENTE Y TAPA; los puentes son los mismos.

Tornillos: M4 x 16 con TUERCA M4 ATRAPADA en la tapa (3) y los puentes (2); M3 x 6 en el holder y la baquelita.
Las tuercas se meten en una pausa de la impresion del frente: las alturas salen en validacion_carcasa.json.

Coordenadas: X = ancho, Y = alto, Z = fondo (0 = cara del frente, FONDO = espalda), viendo el aparato DE FRENTE.
Las cotas ix / iy son interiores (desde la esquina inferior izquierda del hueco).

Uso:  python generar_carcasa.py   -> STL, vistas y validacion en esta carpeta
Requiere: numpy, manifold3d, trimesh, matplotlib
"""
import json
from pathlib import Path
import numpy as np
import manifold3d as md
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

O = Path(__file__).parent
M = md.Manifold

# ============================================================
#  MEDIDAS DE LAS PIEZAS  (las marcadas (*) son tipicas del modulo: CONFIRMALAS CON VERNIER)
# ============================================================
HOLDER = (20.6, 75.8, 21.3)    # holder 18650 de 1 pila: ancho y largo del marco ya probado en la bascula (76.0 x 20.8 con
                               # 0.1 de holgura por lado); (*) el alto es el de la ficha
HOLDER_BARRENO = 55.61         # ficha: separacion entre los dos barrenos de 3.2 mm (ademas va uno al centro)
HOLDER_PIN = 2.4               # las terminales salen a 2.4 mm de cada orilla y bajan 3.3 mm
BOCINA_D = 40.0                # bocina 8 ohms 0.5 W
BOCINA_H = 6.0                 # alto total de la bocina
LCD_VENTANA = 33.2             # area activa de 32.4 mm + holgura
LCD_CUERPO_D = 35.6            # (*) vidrio de la pantalla
LCD_PCB_D = 38.0               # (*) tarjeta redonda (hasta este diametro cabe)
LCD_GRUESO = 5.2               # (*) del vidrio a la espalda de la tarjeta
LCD_OREJA = (19.0, 26.0)       # (*) pestana de los pines: ancho, y cuanto sube desde el centro
LCD_PINES = (20.5, 8.5)        # (*) fila de pines: distancia al centro, y cuanto salen hacia atras
SW_CORTE = (19.4, 13.2)        # switch balancin 117S (15 x 21): corte del panel, para pared de 0.8 a 3.0 mm
SW_FONDO = (13.5, 20.5)        # cuerpo detras del marco, y total hasta la punta de las terminales

# --- tornilleria
M4_PASO, M4_CABEZA = 4.6, (7.2, 4.0)      # M4 x 16 de cabeza cilindrica o redonda
TUERCA = (7.4, 3.6)                       # hueco de la tuerca M4 (7 entre caras x 3.2 de alto): entre caras, alto
CAPA = 0.2                                # altura de capa, para decir en que capa va cada pausa
M4_LARGO = 16.0
M3_PILOTO = 2.5

# ============================================================
#  CAJA
# ============================================================
PARED = 2.4
FRENTE = 2.4
TAPA = 3.0
IN_W, IN_H = 54.5, 91.0        # hueco interior
FONDO = 49.0                   # fondo total con la tapa puesta
R_EXT = 4.4                    # radio de las esquinas
HOLG = 0.25                    # holgura de ajuste

W, H = IN_W + 2 * PARED, IN_H + 2 * PARED
Z_TAPA = FONDO - TAPA          # cara interior de la tapa

# --- frente
BOC = (IN_W / 2, 23.5)                     # centro de la bocina (ix, iy)
LCD = (IN_W / 2, IN_H - LCD_OREJA[1] - 1)  # centro de la pantalla
PUENTE = (8.0, 3.0, 10.2)                  # puentes: ancho, grueso de la barra, alto del bloque del tornillo
PUENTE_X = IN_W - 3.7                      # su tornillo M4 va pegado a la pared derecha; la otra punta entra en la pared izquierda
Z_TUERCA_PUENTE = FRENTE + 0.2             # las tuercas de los puentes quedan casi sobre la cara del frente
#          iy del puente, z donde asienta
P_LCD = (LCD[1] + 6.0, FRENTE + LCD_GRUESO + 1.0)   # 1 mm libre sobre la tarjeta: ahi va cinta de espuma
P_BOC = (BOC[1] - 6.0, FRENTE + BOCINA_H + 0.3)     # 6 mm abajo del centro: todavia pisa el iman

# --- tapa (posiciones interiores, vistas de frente)
PEDESTAL = 2.0                             # el holder va levantado para librar sus terminales
MARCO = (1.6, 5.0)                         # "casita" del holder: grueso y alto de sus paredes
HOLDER_XY = (2.2, 2.0)                     # esquina inferior izquierda del holder

USB = (12.6, 7.0)                          # ventana del USB-C: ancho (en Y), alto (en Z)

# --- baquelita (Proyectos CNC / Proyecto 7 - 191126). Mismas cotas interiores que su pcb/diseno.py:
#     si cambias la placa, cambia las dos. El cobre va hacia la tapa y los modulos hacia el frente,
#     enchufados en headers hembra.
PCB = (23.3, 11.8, 54.0, 77.2)             # ix0, iy0, ix1, iy1
PCB_G = 1.6
PCB_SEP = 4.9                              # de la cara de cobre a la tapa (alto de los postes)
PCB_Z = Z_TAPA - PCB_SEP - PCB_G           # cara de los componentes; la de cobre queda en PCB_Z + PCB_G
PCB_M3 = [(30.6, 75.0), (26.3, 14.0)]      # sus 2 tornillos M3 x 6
PCB_APOYOS = [(41.0, 43.4), (44.4, 27.0), (40.0, 64.5), (51.5, 30.0)]   # columnas donde descansa (lejos de las soldaduras)
PCB_UNA = (37.0, 42.0)                     # una que detiene la orilla de abajo: de ix a ix
MODULO_ALTO = 11.0                         # ESP32 y amplificador sobre la placa: header hembra (8.5) + plastico de su tira (2.5)
TP_ALTO = 2.5                              # el TP4056 va soldado directo sobre 6 pines: solo el plastico de los pines
DUPONT = 16.5                              # tira macho con su conector Dupont puesto (pantalla y switch)
PCB_TP = (26.75, 34.6, 52.95, 52.2)        # tarjeta del TP4056 (su conector queda a 0.25 mm de la pared)
PCB_C3 = (28.52, 54.12, 52.3, 72.12)       # tarjeta de la ESP32-C3 (su conector queda a 0.9 mm de la pared)
PCB_AMP = (35.53, 14.06, 53.33, 33.46)     # tarjeta del MAX98357A (bornera de la bocina hacia arriba)
PCB_BORNERA = (24.45, 26.4, 34.45, 34.0)   # bornera de la bateria (boca hacia abajo)
PCB_J2 = (34.93, 74.03, 52.71, 76.57)      # tira de 7 de la pantalla
PCB_SW = (30.23, 12.73, 32.77, 20.35)      # tira del switch
USB_Z = PCB_Z - MODULO_ALTO - 1.6 - 1.6    # centro del USB-C de la ESP32
USB_Z_TP = PCB_Z - TP_ALTO - 1.6 - 1.6     # centro del USB-C de carga (queda mas cerca de la tapa)
USB_SALIDA = 1.3                           # lo que sobresale el conector USB-C de su tarjeta
R_POSTE = 5.5                              # postes de la tapa (llevan tuerca)
Z_TUERCA_TAPA = FONDO - 1.6 - M4_LARGO + 3.6   # la punta del tornillo pasa 3.6 mm de la tuerca
POSTES = [(R_POSTE + 0.2, IN_H - R_POSTE - 0.2), (IN_W - R_POSTE - 0.2, IN_H - R_POSTE - 0.2), (IN_W - R_POSTE - 0.2, R_POSTE + 0.2)]
SW = (29.0, 23.0)                              # switch en la pared de arriba: centro (ix, z)


# ============================================================
#  AYUDAS
# ============================================================
def caja(ix0, ix1, iy0, iy1, z0, z1):
    return M.cube([ix1 - ix0, iy1 - iy0, z1 - z0]).translate([PARED + ix0, PARED + iy0, z0])


def cil(ix, iy, r, z0, z1, r1=None, seg=96):
    return M.cylinder(z1 - z0, r, r if r1 is None else r1, circular_segments=seg).translate([PARED + ix, PARED + iy, z0])


def redondeado(x0, y0, x1, y1, r, z0, z1, n=16):
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, n)):
            pts.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return md.CrossSection([np.array(pts)], md.FillRule.Positive).extrude(z1 - z0).translate([0, 0, z0])


def hexa(ix, iy, z0, z1):
    """hueco hexagonal de una tuerca M4, con dos caras paralelas a las paredes laterales"""
    r = TUERCA[0] / 2 / np.cos(np.pi / 6)
    pts = np.array([(r * np.cos(a), r * np.sin(a)) for a in np.radians(np.arange(30, 390, 60))])
    return md.CrossSection([pts], md.FillRule.Positive).extrude(z1 - z0).translate([PARED + ix, PARED + iy, z0])


def corazon():
    """centros de los barrenos de la rejilla: malla hexagonal recortada con un corazon"""
    paso, esc, pts = 3.3, 13.5, []
    for j in range(-8, 9):
        for i in range(-8, 9):
            x, y = (i + 0.5 * (j % 2)) * paso, j * paso * 0.866
            u, v = x / esc, (y + 1.5) / esc
            if (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0 and np.hypot(x, y) <= BOCINA_D / 2 - 2.6:
                pts.append((x, y))
    return pts


# ============================================================
#  FRENTE (cara + 4 paredes)
# ============================================================
def frente():
    s = redondeado(0, 0, W, H, R_EXT, 0, Z_TAPA) - redondeado(PARED, PARED, W - PARED, H - PARED, R_EXT - PARED, FRENTE, FONDO)
    # anillo de asiento de la bocina
    s += cil(*BOC, BOCINA_D / 2 + HOLG + 1.4, FRENTE - 0.1, FRENTE + 3.0)
    # puentes de la pantalla y la bocina: poste del tornillo M4 junto a la pared derecha
    for py, z in (P_LCD, P_BOC):
        s += caja(PUENTE_X - 4.5, IN_W, py - 5.0, py + 5.0, FRENTE - 0.1, z)
    # postes de los tornillos de la tapa
    for px, py in POSTES:
        s += cil(px, py, R_POSTE, FRENTE - 0.1, Z_TAPA) + \
            caja(0 if px < IN_W / 2 else px, px if px < IN_W / 2 else IN_W, py - R_POSTE, py + R_POSTE, FRENTE - 0.1, Z_TAPA) + \
            caja(px - R_POSTE, px + R_POSTE, 0 if py < IN_H / 2 else py, py if py < IN_H / 2 else IN_H, FRENTE - 0.1, Z_TAPA)
        s -= cil(px, py, M4_PASO / 2, Z_TUERCA_TAPA - 4.5, Z_TAPA + 1) + hexa(px, py, Z_TUERCA_TAPA, Z_TUERCA_TAPA + TUERCA[1])
    s = s ^ redondeado(0, 0, W, H, R_EXT, 0, Z_TAPA)          # nada sale del contorno
    # pantalla: ventana con chaflan hacia afuera
    s -= cil(*LCD, LCD_VENTANA / 2, -1, FRENTE + 1)
    s -= cil(*LCD, LCD_VENTANA / 2 + 1.2, 0, 1.2, r1=LCD_VENTANA / 2)
    # bocina: su hueco y la rejilla de corazon
    s -= cil(*BOC, BOCINA_D / 2 + HOLG, FRENTE, FRENTE + BOCINA_H + 3)
    for x, y in corazon():
        s -= cil(BOC[0] + x, BOC[1] + y, 1.2, -1, FRENTE + 1, seg=24)
    # puentes: piloto del tornillo y, en la pared izquierda, la bolsa donde entra la punta
    for py, z in (P_LCD, P_BOC):
        s -= cil(PUENTE_X, py, M4_PASO / 2, 2.0, z + 1) + hexa(PUENTE_X, py, Z_TUERCA_PUENTE, Z_TUERCA_PUENTE + TUERCA[1])
        s -= caja(-1.4, 0.2, py - PUENTE[0] / 2 - 0.3, py + PUENTE[0] / 2 + 0.3, z - 0.2, z + PUENTE[1] + 0.5)
    # ventanas de los USB-C (pared derecha): una para la carga (TP4056) y otra para la ESP32
    for r, zc in ((PCB_TP, USB_Z_TP), (PCB_C3, USB_Z)):
        yc = (r[1] + r[3]) / 2
        s -= caja(IN_W - 0.1, IN_W + PARED + 1, yc - USB[0] / 2, yc + USB[0] / 2, zc - USB[1] / 2, zc + USB[1] / 2)
    # switch balancin 117S (pared de arriba): entra a presion por fuera, lo largo a lo ancho del aparato
    s -= caja(SW[0] - SW_CORTE[0] / 2, SW[0] + SW_CORTE[0] / 2, IN_H - 0.5, IN_H + PARED + 1, SW[1] - SW_CORTE[1] / 2, SW[1] + SW_CORTE[1] / 2)
    return s


def puente(py, z):
    """barra que aprieta por atras: la punta izquierda entra en la pared y el bloque derecho lleva un M4 x 16"""
    A, G, B = PUENTE
    p = caja(-1.2, IN_W - 0.3, py - A / 2, py + A / 2, z, z + G) + caja(PUENTE_X - 4.5, IN_W - 0.3, py - A / 2, py + A / 2, z, z + B)
    return p - cil(PUENTE_X, py, M4_PASO / 2, z - 1, z + B + 1)


# ============================================================
#  TAPA TRASERA (lleva el holder y las tres tarjetas)
# ============================================================
def tapa():
    Z = Z_TAPA + 0.1
    t = redondeado(0, 0, W, H, R_EXT, Z_TAPA, FONDO)
    # ceja que entra en el frente y centra la tapa
    c = redondeado(PARED + HOLG, PARED + HOLG, W - PARED - HOLG, H - PARED - HOLG, R_EXT - PARED - HOLG, Z_TAPA - 3, Z) - \
        redondeado(PARED + HOLG + 1.6, PARED + HOLG + 1.6, W - PARED - HOLG - 1.6, H - PARED - HOLG - 1.6, 0.6, Z_TAPA - 4, Z_TAPA + 1)
    for px, py in POSTES:
        c -= caja(px - R_POSTE - 0.5, px + R_POSTE + 0.5, py - R_POSTE - 0.5, py + R_POSTE + 0.5, 0, FONDO)
        c -= caja(0 if px < IN_W / 2 else px, px if px < IN_W / 2 else IN_W, py - R_POSTE - 0.5, py + R_POSTE + 0.5, 0, FONDO)
        c -= caja(px - R_POSTE - 0.5, px + R_POSTE + 0.5, 0 if py < IN_H / 2 else py, py if py < IN_H / 2 else IN_H, 0, FONDO)
    c -= caja(IN_W - 3, IN_W, PCB[1] - 1, PCB[3] + 1, 0, FONDO)                  # junto a la baquelita no hay ceja: ahi caen sus soldaduras
    t += c

    # --- holder: pedestal + "casita" que lo abraza, con dos canales para sus terminales y los cables
    hx, hy = HOLDER_XY
    g, h = MARCO
    zp = Z_TAPA - PEDESTAL
    marco = caja(hx - 0.1 - g, hx + HOLDER[0] + 0.1 + g, hy - 0.1 - g, hy + HOLDER[1] + 0.1 + g, zp - h, Z) - \
        caja(hx - 0.1, hx + HOLDER[0] + 0.1, hy - 0.1, hy + HOLDER[1] + 0.1, zp - h - 1, zp)
    t += marco ^ redondeado(PARED + HOLG, PARED + HOLG, W - PARED - HOLG, H - PARED - HOLG, R_EXT - PARED - HOLG, 0, FONDO)   # la esquina sigue el redondeo de la caja
    for y in (hy + HOLDER_PIN, hy + HOLDER[1] - HOLDER_PIN):
        t -= caja(hx + 3, hx + HOLDER[0] + 3, y - 2.5, y + 2.5, zp - h - 1, Z_TAPA + 1.8)
    for y in (hy + HOLDER[1] / 2, hy + HOLDER[1] / 2 - HOLDER_BARRENO / 2, hy + HOLDER[1] / 2 + HOLDER_BARRENO / 2):
        t -= cil(hx + HOLDER[0] / 2, y, M3_PILOTO / 2, zp - 1, FONDO - 0.8)

    # --- baquelita: la pared derecha de la casita del holder se baja para que la placa pase por encima
    zb = PCB_Z + PCB_G                          # cara de cobre: aqui asienta la placa
    t -= caja(hx + HOLDER[0] + 0.1, hx + HOLDER[0] + 0.1 + g + 0.6, PCB[1] - 1, PCB[3] + 0.6, zp - h - 1, zb + 0.4)
    # postes de sus 2 tornillos M3 y columnas de apoyo
    for px, py in PCB_M3:
        t += cil(px, py, 3.0, zb, Z)
    for px, py in PCB_APOYOS:
        t += cil(px, py, 2.0, zb, Z)
    # una en la orilla de abajo: la placa entra primero aqui y luego se atornilla
    ux0, ux1 = PCB_UNA
    t += caja(ux0, ux1, PCB[1] - 1.7, PCB[1] - 0.25, PCB_Z - 1.4, Z) + caja(ux0, ux1, PCB[1] - 0.3, PCB[1] + 0.9, PCB_Z - 1.4, PCB_Z - 0.25)
    for px, py in PCB_M3:
        t -= cil(px, py, M3_PILOTO / 2, zb - 1, FONDO - 0.8)

    # --- tornillos M4 de la tapa (cabeza embutida 1.6 mm)
    for px, py in POSTES:
        t -= cil(px, py, M4_PASO / 2, Z_TAPA - 5, FONDO + 1)
        t -= cil(px, py, M4_CABEZA[0] / 2 + 0.5, FONDO - 1.6, FONDO + 1)
    return t


# ============================================================
#  COMPONENTES (bultos para revisar que nada choque)
# ============================================================
def componentes():
    hx, hy = HOLDER_XY
    zm = PCB_Z - MODULO_ALTO                   # cara de abajo de las tarjetas de la ESP32 y el amplificador
    zt = PCB_Z - TP_ALTO                       # cara de abajo de la tarjeta del TP4056

    def tarjeta(r, z=zm):
        return caja(r[0], r[2], r[1], r[3], z - 1.6, z)

    def usb(x1, yc, z=zm):                     # conector USB-C: 7.4 de largo, 9 de ancho, 3.2 de alto
        return caja(x1 - 7.4, x1, yc - 4.5, yc + 4.5, z - 1.6 - 3.2, z - 1.6)

    def cabeza(ix, iy, z):
        return cil(ix, iy, M4_CABEZA[0] / 2, z, z + M4_CABEZA[1])

    def junta(lista):
        r = M()
        for m in lista:
            r += m
        return r
    ax = (PCB_AMP[0] + PCB_AMP[2]) / 2
    return {
        'holder': caja(hx, hx + HOLDER[0], hy, hy + HOLDER[1], Z_TAPA - PEDESTAL - HOLDER[2], Z_TAPA - PEDESTAL),
        'bocina': cil(*BOC, BOCINA_D / 2, FRENTE, FRENTE + BOCINA_H),
        'pantalla': cil(*LCD, LCD_CUERPO_D / 2, FRENTE, FRENTE + LCD_GRUESO - 1.6) + cil(*LCD, LCD_PCB_D / 2, FRENTE + LCD_GRUESO - 1.6, FRENTE + LCD_GRUESO)
                    + caja(LCD[0] - LCD_OREJA[0] / 2, LCD[0] + LCD_OREJA[0] / 2, LCD[1], LCD[1] + LCD_OREJA[1], FRENTE + LCD_GRUESO - 1.6, FRENTE + LCD_GRUESO)
                    + caja(LCD[0] - 10.2, LCD[0] + 10.2, LCD[1] + LCD_PINES[0] - 1.3, LCD[1] + LCD_PINES[0] + 1.3, FRENTE + LCD_GRUESO, FRENTE + LCD_GRUESO + LCD_PINES[1]),
        'baquelita': caja(PCB[0], PCB[2], PCB[1], PCB[3], PCB_Z, PCB_Z + PCB_G),
        # lo que sobresalen las soldaduras por la cara de cobre (se dejan libres los postes y las columnas)
        'soldaduras': caja(PCB[0] + 1.5, PCB[2] - 1.0, PCB[1] + 1.5, PCB[3] - 1.0, PCB_Z + PCB_G, PCB_Z + PCB_G + 1.8)
                      - junta(cil(px, py, 3.2, 0, FONDO) for px, py in PCB_M3 + PCB_APOYOS),
        'tp4056': tarjeta(PCB_TP, zt) + usb(PCB_TP[2] + USB_SALIDA, (PCB_TP[1] + PCB_TP[3]) / 2, zt),
        'c3': tarjeta(PCB_C3) + usb(PCB_C3[2] + USB_SALIDA, (PCB_C3[1] + PCB_C3[3]) / 2),
        # headers hembra + tiras de pines de la ESP32 y el amplificador, pines del TP4056, y los Dupont de la pantalla y del switch
        'headers': caja(PCB_C3[0] + 1.3, PCB_C3[0] + 21.7, PCB_C3[1], PCB_C3[1] + 2.7, zm, PCB_Z) + caja(PCB_C3[0] + 1.3, PCB_C3[0] + 21.7, PCB_C3[3] - 2.7, PCB_C3[3], zm, PCB_Z)
                   + caja(PCB_AMP[0], PCB_AMP[2], PCB_AMP[1] + 1.2, PCB_AMP[1] + 3.9, zm, PCB_Z)
                   + caja(PCB_TP[0] + 1.6, PCB_TP[0] + 4.2, PCB_TP[1], PCB_TP[3], zt, PCB_Z) + caja(PCB_TP[2] - 2.9, PCB_TP[2] - 0.3, PCB_TP[1], PCB_TP[3], zt, PCB_Z),
        'dupont': caja(PCB_J2[0], PCB_J2[2], PCB_J2[1], PCB_J2[3], PCB_Z - DUPONT, PCB_Z) + caja(PCB_SW[0], PCB_SW[2], PCB_SW[1], PCB_SW[3], PCB_Z - DUPONT, PCB_Z),
        'amp': tarjeta(PCB_AMP) + caja(ax - 3.6, ax + 3.6, PCB_AMP[3] - 7.2, PCB_AMP[3], zm - 1.6 - 8.5, zm - 1.6),
        'bornera_bat': caja(PCB_BORNERA[0], PCB_BORNERA[2], PCB_BORNERA[1], PCB_BORNERA[3], PCB_Z - 10.0, PCB_Z),
        'tornillos_baquelita': junta(cil(px, py, 2.8, PCB_Z - 2.2, PCB_Z) for px, py in PCB_M3),
        'switch': caja(SW[0] - SW_CORTE[0] / 2, SW[0] + SW_CORTE[0] / 2, IN_H + PARED - SW_FONDO[0], IN_H + PARED, SW[1] - SW_CORTE[1] / 2, SW[1] + SW_CORTE[1] / 2)
                  + caja(SW[0] - 6, SW[0] + 6, IN_H + PARED - SW_FONDO[1] + 2, IN_H + PARED - SW_FONDO[0], SW[1] - 3, SW[1] + 3),
        'tornillos_puentes': cabeza(PUENTE_X, P_LCD[0], P_LCD[1] + PUENTE[2]) + cabeza(PUENTE_X, P_BOC[0], P_BOC[1] + PUENTE[2]),
    }


def malla(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mm.vert_properties)[:, :3], faces=np.asarray(mm.tri_verts), process=False)


# ============================================================
#  VISTAS
# ============================================================
def vistas(comp):
    fig, ax = plt.subplots(1, 3, figsize=(15, 8.2))
    for a, t in zip(ax, ('Frente', 'Interior del frente (visto desde atras)', 'Tapa trasera (vista desde adentro)')):
        a.set_aspect('equal'); a.set_title(t); a.set_xlim(-3, W + 3); a.set_ylim(-3, H + 3); a.axis('off')
        a.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.6))
    P = PARED
    ax[0].add_patch(Circle((P + LCD[0], P + LCD[1]), LCD_VENTANA / 2, fc='#223', ec='k'))
    for x, y in corazon():
        ax[0].add_patch(Circle((P + BOC[0] + x, P + BOC[1] + y), 1.2, fc='#d33', ec='none'))
    ax[0].add_patch(Circle((P + BOC[0], P + BOC[1]), BOCINA_D / 2, fill=False, ls=':', ec='gray'))
    ax[0].text(W / 2, H + 0.6, 'switch 117S arriba', ha='center', fontsize=8)
    ax[0].text(W + 0.5, P + (PCB_TP[1] + PCB_TP[3]) / 2, 'USB carga', rotation=90, va='center', fontsize=8)
    ax[0].text(W + 0.5, P + (PCB_C3[1] + PCB_C3[3]) / 2, 'USB ESP32', rotation=90, va='center', fontsize=8)

    def esp(x):          # visto desde atras, X se voltea
        return W - x
    a = ax[1]
    a.add_patch(Rectangle((P, P), IN_W, IN_H, fill=False, ec='gray'))
    a.add_patch(Circle((esp(P + LCD[0]), P + LCD[1]), LCD_PCB_D / 2, fc='#9cf', ec='k'))
    a.add_patch(Rectangle((esp(P + LCD[0] + LCD_OREJA[0] / 2), P + LCD[1]), LCD_OREJA[0], LCD_OREJA[1], fc='#9cf', ec='k'))
    a.add_patch(Circle((esp(P + BOC[0]), P + BOC[1]), BOCINA_D / 2, fc='#ccc', ec='k'))
    for py, _ in (P_LCD, P_BOC):
        a.add_patch(Rectangle((esp(P + IN_W), P + py - PUENTE[0] / 2), IN_W, PUENTE[0], fc='#fc6', ec='k', alpha=.8))
        a.add_patch(Circle((esp(P + PUENTE_X), P + py), 2.2, fc='w', ec='k'))
    for px, py in POSTES:
        a.add_patch(Circle((esp(P + px), P + py), R_POSTE, fc='#888', ec='k'))
    a.add_patch(Rectangle((esp(P + SW[0] + SW_CORTE[0] / 2), P + IN_H + PARED - SW_FONDO[0]), SW_CORTE[0], SW_FONDO[0], fc='#6c6', ec='k', alpha=.8))
    a.text(esp(P + SW[0]), P + IN_H - 4, 'switch 117S', ha='center', fontsize=7)
    a.text(esp(P + LCD[0]), P + LCD[1] - 9, 'pantalla', ha='center'); a.text(esp(P + BOC[0]), P + BOC[1] - 9, 'bocina', ha='center')
    a.text(esp(P + LCD[0]), P + P_LCD[0], 'puente (M4)', ha='center', va='center', fontsize=7)
    a.text(esp(P + BOC[0]), P + P_BOC[0], 'puente (M4)', ha='center', va='center', fontsize=7)
    a = ax[2]
    a.add_patch(Rectangle((P, P), IN_W, IN_H, fill=False, ec='gray'))
    hx, hy = HOLDER_XY
    a.add_patch(Rectangle((P + hx - 1.7, P + hy - 1.7), HOLDER[0] + 3.4, HOLDER[1] + 3.4, fc='#b97', ec='k'))
    a.add_patch(Rectangle((P + hx, P + hy), HOLDER[0], HOLDER[1], fc='#fd8', ec='k'))
    a.text(P + hx + HOLDER[0] / 2, P + hy + HOLDER[1] / 2, 'holder\n18650', ha='center', va='center', fontsize=8)
    a.add_patch(Rectangle((P + PCB[0], P + PCB[1]), PCB[2] - PCB[0], PCB[3] - PCB[1], fc='#e9dcb5', ec='k'))
    for n, r, c in (('ESP32-C3', PCB_C3, '#8d8'), ('TP4056', PCB_TP, '#8bf'), ('MAX\n98357A', PCB_AMP, '#c9f'), ('BAT', PCB_BORNERA, '#6c6')):
        a.add_patch(Rectangle((P + r[0], P + r[1]), r[2] - r[0], r[3] - r[1], fc=c, ec='k', alpha=.85))
        a.text(P + (r[0] + r[2]) / 2, P + (r[1] + r[3]) / 2, n, ha='center', va='center', fontsize=8)
    for px, py in PCB_M3:
        a.add_patch(Circle((P + px, P + py), 2.8, fc='w', ec='k'))
    a.text(P + PCB[0] + 1, P + PCB[3] + 0.6, 'baquelita (2 M3)', fontsize=7)
    for px, py in POSTES:
        a.add_patch(Circle((P + px, P + py), M4_PASO / 2, fc='w', ec='k'))
    a.text(W + 0.5, P + (PCB_TP[1] + PCB_TP[3]) / 2, 'USB carga ->', rotation=90, va='center', fontsize=8)
    a.text(W + 0.5, P + (PCB_C3[1] + PCB_C3[3]) / 2, 'USB ESP32 ->', rotation=90, va='center', fontsize=8)
    fig.suptitle(f'Latido - carcasa {W:.1f} x {H:.1f} x {FONDO:.1f} mm', fontsize=14)
    fig.tight_layout(); fig.savefig(O / 'Vista_Carcasa.png', dpi=110); plt.close(fig)

    # corte lateral (Y-Z)
    fig, a = plt.subplots(figsize=(6, 9)); a.set_aspect('equal'); a.axis('off')
    a.set_title('Corte lateral: frente a la izquierda, tapa a la derecha')
    a.add_patch(Rectangle((0, 0), FONDO, H, fill=False, lw=1.6)); a.add_patch(Rectangle((Z_TAPA, 0), TAPA, H, fc='#bbb'))
    a.add_patch(Rectangle((0, 0), FRENTE, H, fc='#bbb'))
    for n, c in (('holder', '#fd8'), ('bocina', '#ccc'), ('pantalla', '#9cf'), ('baquelita', '#e9dcb5'), ('c3', '#8d8'), ('tp4056', '#8bf'), ('amp', '#c9f'), ('bornera_bat', '#6c6'), ('switch', '#6c6')):
        b = malla(comp[n]).bounds
        a.add_patch(Rectangle((b[0][2], b[0][1]), b[1][2] - b[0][2], b[1][1] - b[0][1], fc=c, ec='k', alpha=.75))
        a.text((b[0][2] + b[1][2]) / 2, (b[0][1] + b[1][1]) / 2, n, ha='center', va='center', fontsize=8)
    a.set_xlim(-3, FONDO + 3); a.set_ylim(-3, H + 3)
    fig.tight_layout(); fig.savefig(O / 'Vista_Corte.png', dpi=110); plt.close(fig)


# ============================================================
if __name__ == '__main__':
    # el STL del puente es uno solo (se imprimen 2): el de la pantalla y el de la bocina son iguales
    piezas = {'Latido_Frente': frente(), 'Latido_Tapa': tapa(), 'Latido_Puente': puente(*P_LCD)}
    ensamble = dict(piezas, puente_bocina=puente(*P_BOC))
    comp = componentes()
    rep = {'exterior_mm': [round(W, 1), round(H, 1), FONDO], 'piezas': {}, 'choques_mm3': {}}
    for n, m in piezas.items():
        t = malla(m)
        rep['piezas'][n] = {'cerrada': bool(t.is_watertight), 'cuerpos': int(t.body_count), 'volumen_cm3': round(t.volume / 1000, 1),
                            'medidas_mm': [round(float(v), 1) for v in t.extents]}
        imp = t.copy()
        if n == 'Latido_Tapa':                        # se imprime con la cara de afuera en la cama
            imp.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        imp.apply_translation(-imp.bounds[0])
        imp.export(O / f'{n}.stl')
    # choques: todo contra todo
    todo = {**ensamble, **comp}
    nombres = list(todo)
    for i, a in enumerate(nombres):
        for b in nombres[i + 1:]:
            v = (todo[a] ^ todo[b]).volume()
            if v > 0.5: rep['choques_mm3'][f'{a} / {b}'] = round(v, 1)
    hueco = IN_W * IN_H * (Z_TAPA - FRENTE) - sum(c.volume() for c in comp.values()) \
        - sum(m.volume() for n, m in ensamble.items() if n != 'Latido_Frente') + W * H * TAPA
    rep['aire_para_la_bocina_cm3'] = round(hueco / 1000)
    rep['rejilla_barrenos'] = len(corazon())
    rep['usb'] = {'esp32_centro_z_mm': round(USB_Z, 2), 'carga_centro_z_mm': round(USB_Z_TP, 2), 'ventana_mm': list(USB),
                  'eje_carga_iy_mm': (PCB_TP[1] + PCB_TP[3]) / 2, 'eje_esp32_iy_mm': round((PCB_C3[1] + PCB_C3[3]) / 2, 2),
                  'baquelita_cara_componentes_z_mm': round(PCB_Z, 2), 'esp32_y_amplificador_sobre_la_placa_mm': MODULO_ALTO,
                  'tp4056_sobre_la_placa_mm': TP_ALTO}
    def pausa(z):                # la pausa va ANTES de la primera capa que tapa el hexagono
        return {'altura_mm': round(z, 2), 'pausa_antes_de_la_capa': int(round(z / CAPA)) + 1}
    rep['pausas_para_tuercas_M4'] = {
        'Latido_Frente': [dict(pausa(Z_TUERCA_PUENTE + TUERCA[1]), tuercas=2, donde='postes de los puentes'),
                          dict(pausa(Z_TUERCA_TAPA + TUERCA[1]), tuercas=3, donde='postes de la tapa')],
        'Latido_Tapa': [],
        'nota': f'capas de {CAPA} mm, primera capa incluida; con otro perfil guiate por la altura'}
    (O / 'validacion_carcasa.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf-8')
    vistas(comp)
    print(json.dumps(rep, indent=1, ensure_ascii=False))
