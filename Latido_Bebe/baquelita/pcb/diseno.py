"""Baquelita v1 de "Latido" (ESP32-C3 Super Mini + TP4056 tipo C + MAX98357A): diseno y DRC.

Una cara, sin puentes, para fresar en la CNC con la V-bit de 0.3 (o mandar a fabricar: ver ../easyeda).
El cobre va ABAJO (hacia la tapa de la carcasa). La ESP32-C3 y el MAX98357A van enchufados en HEADERS HEMBRA
(quedan 11 mm sobre la placa: 8.5 del header + 2.5 del plastico de su tira); el TP4056 va soldado directo sobre
6 pines (queda a 2.5 mm).

Coordenadas de este archivo: mm, "interiores" de la carcasa de Latido_Bebe/carcasa/generar_carcasa.py
(ix a la derecha, iy hacia arriba, viendo el aparato DE FRENTE = viendo la placa por el lado de los
componentes). La placa va de (X0, Y0) a (X1, Y1); al exportar se resta (X0, Y0).

Uso:  python diseno.py     -> DRC en pantalla + ../gerber/*, montaje.png, cobre.png y plantilla_1a1.pdf
"""
import collections, itertools, math, os

AQUI = os.path.dirname(os.path.abspath(__file__))
X0, Y0, X1, Y1 = 23.3, 11.8, 54.0, 77.2            # contorno de la placa (30.7 x 65.4 mm)

SEN, POT = 0.8, 1.0                                 # anchos de pista: senal y alimentacion
HDR = (1.9, 1.0)                                    # (pad, barreno) tiras de pines y resistencias
TPP = (2.4, 1.2)                                    # pads del TP4056: barreno holgado, sus medidas salen de una foto
BOR = (3.0, 1.3)                                    # bornera de 5.0 mm (sale con la broca de 1.2)
CAB = (2.4, 1.0)                                    # pines del switch (tira de 3 sin el pin de en medio)
M3 = [(30.6, 75.0), (26.3, 14.0)]                   # tornillos M3: barreno de 3.2 (en el taladro van como guia de 1.0)
M3_R, CABEZA_R = 1.6, 2.9

# ---------------- modulos ----------------
P = 2.54
C3_X = [31.12 + P * k for k in range(8)]            # ESP32-C3 Super Mini, USB hacia la derecha
C3_YB, C3_YT = 55.5, 55.5 + 15.24
TP_XF, TP_XU, TP_YC = 29.75, 51.4, 43.4             # TP4056: pads del fondo, pads junto al USB y eje (= eje de la ventana)
TP_DOUT, TP_DB = 7.2, 3.8                           # del eje a OUT+/OUT- (e IN+/IN-) y a B+/B-
TP_USB = TP_XU + 2.85                               # hasta donde llega la boca del conector (queda 0.25 mm antes de la pared)
AMP_X = [36.81 + P * k for k in range(7)]           # MAX98357A: tira de 7 abajo, bornera de la bocina arriba
AMP_Y = 16.6
J1 = (26.95, 31.95, 30.2)                           # bornera de la bateria: x de (-), x de (+), y. Boca hacia abajo
MODULOS = {                                         # tarjeta de cada modulo: x0, y0, x1, y1
    'ESP32-C3': (C3_X[0] - 2.6, C3_YB - 1.38, C3_X[7] + 3.4, C3_YT + 1.38),
    'TP4056': (TP_XU + 1.55 - 26.2, TP_YC - 8.8, TP_XU + 1.55, TP_YC + 8.8),
    'MAX98357A': (AMP_X[3] - 8.9, AMP_Y - P, AMP_X[3] + 8.9, AMP_Y - P + 19.4),
    'BAT': ((J1[0] + J1[1]) / 2 - 5.0, J1[2] - 3.8, (J1[0] + J1[1]) / 2 + 5.0, J1[2] + 3.8),
}

pads = []                                           # dict(id, x, y, d, h, net, forma)
def pad(pid, x, y, tipo, net, forma='C'):
    pads.append(dict(id=pid, x=x, y=y, d=tipo[0], h=tipo[1], net=net, forma=forma))

C3_BAJO = ['IO0', 'IO1', 'IO2', 'IO3', 'IO4', '3V3', 'GND', '5V']
C3_ALTO = ['IO21', 'IO20', 'IO10', 'IO9', 'IO8', 'IO7', 'IO6', 'IO5']
RED_C3 = {'IO0': 'ADC', 'IO1': 'LRC', 'IO3': 'BCLK', 'IO4': 'DIN', '3V3': '3V3', 'GND': 'GND', '5V': 'VSYS',
          'IO20': 'LCD_RST', 'IO10': 'LCD_CS', 'IO8': 'LCD_DC', 'IO7': 'LCD_SDA', 'IO6': 'LCD_SCL'}
for x, n in zip(C3_X, C3_BAJO):
    pad('U1.' + n, x, C3_YB, HDR, RED_C3.get(n, ''), 'R' if n == '5V' else 'C')
for x, n in zip(C3_X, C3_ALTO):
    pad('U1.' + n, x, C3_YT, HDR, RED_C3.get(n, ''))

LCD_Y = 75.3                                        # tira de 7 pines para los Dupont de la pantalla
LCD = [('RST', 'LCD_RST'), ('CS', 'LCD_CS'), ('DC', 'LCD_DC'), ('SDA', 'LCD_SDA'), ('SCL', 'LCD_SCL'),
       ('VCC', '3V3'), ('GND', 'GND')]
for k, (n, net) in enumerate(LCD):
    pad('J2.' + n, C3_X[2] + P * k, LCD_Y, HDR, net, 'R' if n == 'GND' else 'C')

pad('U2.OUT-', TP_XF, TP_YC + TP_DOUT, TPP, 'GND')
pad('U2.B-', TP_XF, TP_YC + TP_DB, TPP, 'BAT-')
pad('U2.B+', TP_XF, TP_YC - TP_DB, TPP, 'BAT+')
pad('U2.OUT+', TP_XF, TP_YC - TP_DOUT, TPP, 'BAT+')    # en el modulo OUT+ y B+ son el mismo punto
pad('U2.IN-', TP_XU, TP_YC + TP_DOUT, TPP, 'ancla1')   # solo sujetan el extremo del USB
pad('U2.IN+', TP_XU, TP_YC - TP_DOUT, TPP, 'ancla2')

AMP = [('LRC', 'LRC'), ('BCLK', 'BCLK'), ('DIN', 'DIN'), ('GAIN', ''), ('SD', ''), ('GND', 'GND'), ('VIN', 'VSYS')]
for x, (n, net) in zip(AMP_X, AMP):
    pad('U3.' + n, x, AMP_Y, HDR, net, 'R' if n == 'VIN' else 'C')

pad('J1.-', J1[0], J1[2], BOR, 'BAT-')
pad('J1.+', J1[1], J1[2], BOR, 'BAT+', 'R')
pad('SW.1', 31.5, 14.0 + 2 * P, CAB, 'BAT+')
pad('SW.2', 31.5, 14.0, CAB, 'VSYS')
R_XN, R_XI, R1_Y, R2_Y = 34.45, 26.83, 22.1, 24.9   # divisor de la bateria: 2 x 100 k acostadas (7.62 mm)
pad('R1.a', R_XI, R1_Y, HDR, 'BAT+')
pad('R1.b', R_XN, R1_Y, HDR, 'ADC')
pad('R2.a', R_XN, R2_Y, HDR, 'ADC')
pad('R2.b', R_XI, R2_Y, HDR, 'GND')
PD = {p['id']: (p['x'], p['y']) for p in pads}

# ---------------- pistas ----------------
tracks = []
def tr(net, w, *pts):
    tracks.append(dict(net=net, w=w, pts=[PD[p] if isinstance(p, str) else p for p in pts]))

# pantalla: los GPIO de la fila de arriba suben derecho a su pad
tr('LCD_RST', SEN, 'U1.IO20', (C3_X[1], 72.2), (C3_X[2], 72.2 + P), 'J2.RST')
tr('LCD_CS', SEN, 'U1.IO10', (C3_X[2], 72.2), (C3_X[3], 72.2 + P), 'J2.CS')
tr('LCD_DC', SEN, 'U1.IO8', 'J2.DC')
tr('LCD_SDA', SEN, 'U1.IO7', 'J2.SDA')
tr('LCD_SCL', SEN, 'U1.IO6', 'J2.SCL')
# 3V3 y GND de la pantalla: salen por debajo del modulo y rodean el extremo del USB
tr('3V3', SEN, 'U1.3V3', (C3_X[5], 59.6), (50.9, 59.6), (50.9, 72.6), (48.9, 74.6), 'J2.VCC')
tr('GND', POT, 'U1.GND', (C3_X[6], 57.6), (52.5, 57.6), (52.5, 73.8), (51.44, 74.86), 'J2.GND')
# I2S, bateria y alimentacion bajan por debajo del TP4056 hasta el amplificador
tr('ADC', SEN, 'U1.IO0', (C3_X[0], 53.6), (32.2, 52.52), (32.2, 38.6), (R_XN, 36.35), 'R2.a', 'R1.b')
tr('LRC', SEN, 'U1.IO1', (C3_X[1], 42.0), (36.5, 39.16), (36.5, 19.4), (AMP_X[0], 19.09), 'U3.LRC')
tr('BCLK', SEN, 'U1.IO3', (C3_X[3], 20.0), (AMP_X[1], 19.39), 'U3.BCLK')
tr('DIN', SEN, 'U1.IO4', (C3_X[4], 20.0), (AMP_X[2], 19.39), 'U3.DIN')
tr('GND', POT, 'U1.GND', (C3_X[6], 23.0), (AMP_X[5], 19.85), 'U3.GND')
tr('VSYS', POT, 'U1.5V', (C3_X[7], 25.6), (AMP_X[6], 22.45), 'U3.VIN')
# por debajo de la tira del amplificador: VSYS al switch y GND a la salida del TP4056
tr('VSYS', SEN, 'U3.VIN', (AMP_X[6], 13.1), (31.5, 13.1), 'SW.2')
tr('GND', SEN, 'U3.GND', (AMP_X[5], 14.5), (34.7, 14.5), (34.7, 14.0 + P), (24.5, 14.0 + P), (24.5, 50.6), 'U2.OUT-')
tr('GND', SEN, (24.5, R2_Y), 'R2.b')
# bateria
tr('BAT-', POT, 'U2.B-', (26.0, 47.2), (26.0, 31.6), 'J1.-')
tr('BAT+', POT, 'U2.B+', (27.55, 39.6), (27.55, 34.3), (28.55, 33.3), (31.95, 33.3), 'J1.+')
tr('BAT+', POT, 'U2.OUT+', (27.55, 36.2))
tr('BAT+', POT, 'J1.+', (31.95, 21.0), 'SW.1')
tr('BAT+', SEN, 'SW.1', (R_XI, 14.0 + 2 * P), 'R1.a')


# ---------------- DRC (geometria exacta con shapely) ----------------
from shapely.geometry import LineString, Point, box


def dps(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def forma_pad(p):
    r = p['d'] / 2
    return box(p['x'] - r, p['y'] - r, p['x'] + r, p['y'] + r) if p['forma'] == 'R' else Point(p['x'], p['y']).buffer(r, 32)


segs = [dict(net=t['net'], w=t['w'], a=a, b=b) for t in tracks for a, b in zip(t['pts'], t['pts'][1:])]
for s in segs:
    s['g'] = LineString([s['a'], s['b']]).buffer(s['w'] / 2, 16)
for p in pads:
    p['g'] = forma_pad(p)
MIN, BORDE = 0.5, 0.7
placa = box(X0, Y0, X1, Y1)
hallazgos, cercanos = [], []


def chk(que, d, lim):
    if lim == MIN:
        cercanos.append((d, que))
    if d < lim - 1e-6:
        hallazgos.append((d, que))


for s in segs:
    for p in pads:
        if p['net'] != s['net']:
            chk(f"pista {s['net']} - pad {p['id']}", s['g'].distance(p['g']), MIN)
    for hx, hy in M3:
        chk(f"pista {s['net']} - barreno M3", s['g'].distance(Point(hx, hy)) - M3_R, MIN)
    chk(f"pista {s['net']} - borde", placa.exterior.distance(s['g']) if placa.contains(s['g']) else -1, BORDE)
for s, q in itertools.combinations(segs, 2):
    if s['net'] != q['net']:
        chk(f"pista {s['net']} - pista {q['net']}", s['g'].distance(q['g']), MIN)
for p, q in itertools.combinations(pads, 2):
    if not (p['net'] and p['net'] == q['net']):
        chk(f"pad {p['id']} - pad {q['id']}", p['g'].distance(q['g']), MIN)
for p in pads:
    for hx, hy in M3:
        chk(f"pad {p['id']} - cabeza M3", p['g'].distance(Point(hx, hy)) - CABEZA_R, 0.2)
    chk(f"pad {p['id']} - borde", placa.exterior.distance(p['g']) if placa.contains(p['g']) else -1, BORDE)

# conectividad: cada red en un solo grupo
par = {}


def f(k):
    par.setdefault(k, k)
    while par[k] != k:
        par[k] = par[par[k]]
        k = par[k]
    return k


def une(a, b):
    par[f(a)] = f(b)


def clave(pt):
    return (round(pt[0], 3), round(pt[1], 3))


for p in pads:
    une(('pad', p['id']), clave((p['x'], p['y'])))
for t in tracks:
    for a, b in zip(t['pts'], t['pts'][1:]):
        une(clave(a), clave(b))
    for pt in t['pts']:                              # una pista que nace a media pista de la misma red (T)
        for s in segs:
            if s['net'] == t['net'] and dps(*pt, *s['a'], *s['b']) < 1e-6:
                une(clave(pt), clave(s['a']))
grupos = collections.defaultdict(set)
for p in pads:
    if p['net']:
        grupos[p['net']].add(f(('pad', p['id'])))
for t in tracks:
    grupos[t['net']].add(f(clave(t['pts'][0])))
for net, g in sorted(grupos.items()):
    if len(g) > 1:
        hallazgos.append((0, f'RED {net} NO CONECTADA ({len(g)} grupos)'))
REDES = {net: sorted(p['id'] for p in pads if p['net'] == net) for net in sorted(grupos)}

if __name__ == '__main__':
    for d, k in sorted(hallazgos):
        print(f'  x {d:5.2f} mm  {k}')
    print('las 6 separaciones mas chicas entre redes:')
    for d, k in sorted(cercanos)[:6]:
        print(f'    {d:5.2f} mm  {k}')
    print(f'placa {X1 - X0:.1f} x {Y1 - Y0:.1f} mm; {len(pads)} pads, {len(segs)} tramos de pista; '
          f'{"DRC OK" if not hallazgos else "DRC CON ERRORES"}')
    import salidas
    salidas.todo()
