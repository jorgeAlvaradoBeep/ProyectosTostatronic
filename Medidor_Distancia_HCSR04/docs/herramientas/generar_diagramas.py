#!/usr/bin/env python3
"""
Genera los diagramas de conexion del Medidor de Distancia HC-SR04.
Desarrollado por Tostatronic - Ing. Jorge Alvarado

Uso (desde cualquier carpeta):
    python generar_diagramas.py
Escribe en ../ (la carpeta docs/):
    conexion-<placa>.svg        diagrama completo de cada placa (README)
    conexion-esp32-simple.svg   version simplificada para video vertical

Los PNG se sacan con rasterizar.mjs (ver ese archivo).

Todas las placas salen del mismo dibujo; cada una se describe en PLACAS:
pines de cada lado en ORDEN FISICO (vista de arriba), que pin va a cada
cable y el texto de su tabla. Los pines vienen de:
  - ESP32 DevKit V1 (30 pines): serigrafia de la placa.
  - ESP32-C5-DevKitC-1 / ESP32-C6-DevKitC-1: guias oficiales de Espressif
    (esp-dev-kits, "Header Block" J1 y J3 y la figura "Pin Layout").
  - ESP32-C3 SuperMini: diagrama de Latido_Bebe/Latido_Bebe/config.h.
  - ESP32-C6 SuperMini: diagrama de variants/makergo_c6_supermini/pins_arduino.h
    del core esp32 3.3.5 (coincide con Bascula_Multiusos, perfil C6-Mini).
  - ESP32-C5 SuperMini: sin pinout confiable -> se dibuja ESQUEMATICA.
  - Arduino UNO R3: tiras estandar (digitales arriba, POWER/ANALOG abajo).

Los cables se trazan como lineas en angulo recto; donde un cable cruza a
otro sin tocarlo se dibuja un "puente" (semicirculo) automaticamente.
"""
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent

# ---------------- paleta (misma que los demas esquematicos del repo) --------
BG = "#FBFBF9"
INK = "#16191C"
MUTED = "#5C666E"
LINE = "#C9CED3"
RED = "#C5391F"     # 5 V
BLK = "#1B1E21"     # GND
TRIG = "#2668BE"    # TRIG
ECHO = "#B85C0A"    # ECHO
NOTA_BG = "#FFF3C4"

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"

# Tipografias como ATRIBUTOS (no CSS 'font:' abreviado): asi se ven igual
# en GitHub, en el navegador y en resvg.  clase -> (familia, tamano, peso)
FUENTES = {
    # diagrama completo
    "lbl": ("m", 12, 400), "lbl2": ("m", 11, 400), "pin": ("m", 10.5, 400),
    "pinb": ("m", 10.5, 700), "wl": ("m", 11, 700), "val": ("m", 12.5, 700),
    "chip": ("m", 13, 700), "ttl": ("m", 16, 700), "sub": ("m", 12, 400),
    "pin9": ("m", 9.5, 400), "pin9b": ("m", 9.5, 700),
    # version simple
    "big": ("s", 44, 700), "mid": ("s", 40, 700), "sval": ("s", 50, 800),
    "blk": ("s", 96, 800), "sttl": ("s", 64, 800), "foot": ("s", 26, 500),
}

PIN_FIN = 290          # y donde terminan las patas del HC-SR04
PASO = 28              # separacion entre pines dibujados


def t(x, y, s, cls, fill=INK, anchor="start", extra=""):
    fam, tam, peso = FUENTES[cls]
    fam = (MONO if fam == "m" else SANS).replace("'", "&apos;")
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{tam}" font-weight="{peso}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{s}</text>')


def w(d, color, width=None):
    sw = f' stroke-width="{width}"' if width else ""
    return f'<path class="w" stroke="{color}"{sw} d="{d}"/>'


def dot(x, y, color, r=4.5):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def rect(x, y, ancho, alto, fill="#FFFFFF", stroke=INK, sw=1.5, rx=3, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{ancho}" height="{alto}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{extra}/>')


def resistencia_v(x, y1, y2, ancho=14):
    """Resistencia vertical (rectangulo IEC) de y1 a y2 centrada en x."""
    return (f'<rect x="{x - ancho / 2}" y="{y1}" width="{ancho}" height="{y2 - y1}" '
            f'rx="2" fill="#FFFFFF" stroke="{INK}" stroke-width="2"/>')


def resistencia_h(x1, x2, y, alto=14):
    return (f'<rect x="{x1}" y="{y - alto / 2}" width="{x2 - x1}" height="{alto}" '
            f'rx="2" fill="#FFFFFF" stroke="{INK}" stroke-width="2"/>')


def transductor(cx, cy, r, escala=1.0):
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#D9DDE1" stroke="{INK}" stroke-width="{2 * escala}"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r * 0.78}" fill="#4A5258" stroke="{INK}" stroke-width="{1.5 * escala}"/>']
    # malla
    paso = r * 0.18
    for k in range(-3, 4):
        dy = k * paso
        dx = (max((r * 0.74) ** 2 - dy ** 2, 0)) ** 0.5
        o.append(f'<path d="M {cx - dx:.1f} {cy + dy:.1f} H {cx + dx:.1f} M {cx + dy:.1f} {cy - dx:.1f} V {cy + dx:.1f}" '
                 f'stroke="#6E777E" stroke-width="{1 * escala}" fill="none"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.2}" fill="#2B3135"/>')
    return o


# ============================================================================
#  CABLES: polilineas en angulo recto, con puentes donde se cruzan
# ============================================================================
def _segmentos(poli):
    return list(zip(poli, poli[1:]))


def _horizontal(s):
    return s[0][1] == s[1][1]


def _cruza(v, h):
    """y donde la horizontal h pasa POR ENCIMA del tramo vertical v (o None)."""
    (vx, va), (_, vb) = v
    (hx1, hy), (hx2, _) = h
    if min(hx1, hx2) + 1 < vx < max(hx1, hx2) - 1 and min(va, vb) + 1 < hy < max(va, vb) - 1:
        return hy
    return None


def dibujar_cables(redes):
    """redes: lista de (color, [polilinea, ...]). Devuelve SVG de cables,
    con un puente en cada vertical que cruza una horizontal de OTRA red, y
    un punto en cada union (3 o mas tramos de la misma red)."""
    horiz = []   # (indice_red, segmento)
    for i, (_, polis) in enumerate(redes):
        for p in polis:
            horiz += [(i, s) for s in _segmentos(p) if _horizontal(s)]
    o, puntos = [], []
    for i, (color, polis) in enumerate(redes):
        for p in polis:
            d = f"M {p[0][0]} {p[0][1]}"
            for s in _segmentos(p):
                (x1, y1), (x2, y2) = s
                if _horizontal(s):
                    d += f" H {x2}"
                    continue
                sentido = 1 if y2 > y1 else -1
                cruces = sorted({c for j, h in horiz if j != i for c in [_cruza(s, h)] if c is not None},
                                key=lambda c: c * sentido)
                for c in cruces:
                    d += (f" V {c - 8 * sentido} A 8 8 0 0 {1 if sentido > 0 else 0} "
                          f"{x2} {c + 8 * sentido}")
                d += f" V {y2}"
            o.append(w(d, color))
        # uniones
        segs = [s for p in polis for s in _segmentos(p)]
        extremos = {pt for s in segs for pt in s}
        for pt in extremos:
            grado = 0
            for a, b in segs:
                if pt in (a, b):
                    grado += 1
                elif (a[0] == b[0] == pt[0] and min(a[1], b[1]) < pt[1] < max(a[1], b[1])) or \
                     (a[1] == b[1] == pt[1] and min(a[0], b[0]) < pt[0] < max(a[0], b[0])):
                    grado += 2
            if grado >= 3:
                puntos.append(dot(pt[0], pt[1], color, 5.5 if color == ECHO else 5))
    return o + puntos


def cruces_en_x(redes, x, excepto):
    """Alturas a las que horizontales de otras redes atraviesan la columna x."""
    ys = []
    for i, (_, polis) in enumerate(redes):
        if i in excepto:
            continue
        for p in polis:
            for s in _segmentos(p):
                if _horizontal(s) and min(s[0][0], s[1][0]) + 1 < x < max(s[0][0], s[1][0]) - 1:
                    ys.append(s[0][1])
    return ys


def hueco(desde, hasta, alto, prohibidos, margen=12, centrado=False):
    """Tramo [y, y+alto] dentro de [desde, hasta] lejos de 'prohibidos': el
    primero desde arriba o, con centrado=True, el mas cercano al centro."""
    libres = [y for y in range(int(desde), int(hasta - alto) + 1, 2)
              if all(not (y - margen < p < y + alto + margen) for p in prohibidos)]
    if not libres:
        return None
    if centrado:
        medio = (desde + hasta - alto) / 2
        return min(libres, key=lambda y: abs(y - medio))
    return libres[0]


# ============================================================================
#  HC-SR04 de frente
# ============================================================================
def sensor(sx1):
    sx2, sy1, sy2 = sx1 + 300, 104, 262
    col = {"VCC": sx1 + 75, "Trig": sx1 + 125, "Echo": sx1 + 175, "GND": sx1 + 225}
    o = [t(sx1 + 150, 96, "HC-SR04 (de frente)", "chip", INK, "middle"),
         rect(sx1, sy1, sx2 - sx1, sy2 - sy1, "#2F6DB0", INK, 2, 6)]
    o += transductor(sx1 + 72, 178, 52)
    o += transductor(sx1 + 228, 178, 52)
    o.append(rect(sx1 + 135, 116, 30, 12, "#D9DDE1", INK, 1, 6))
    o.append(t(sx1 + 12, 124, "T", "wl", "#FFFFFF"))
    o.append(t(sx2 - 12, 124, "R", "wl", "#FFFFFF", "end"))
    for nombre, x in col.items():
        o.append(t(x, 252, nombre, "pinb", "#FFFFFF", "middle"))
        o.append(f'<rect x="{x - 5}" y="{sy2}" width="10" height="10" fill="#2B3135"/>')
        o.append(f'<path d="M {x} {sy2 + 10} V {PIN_FIN}" stroke="#8A939B" stroke-width="3" fill="none"/>')
    return o, col


# ============================================================================
#  PLACAS (vista de arriba). Cada pin: (nombre en la placa) o None = hueco.
# ============================================================================
PLACAS = {
    "esp32": dict(
        archivo="conexion-esp32", forma="devkit_esp32", lado="izq",
        titulo="ESP32 DevKit + HC-SR04 — medidor de distancia",
        sub="ESP32 visto desde arriba (antena arriba, USB abajo) · ECHO baja de 5 V a 3.3 V con un divisor",
        aria="un ESP32 DevKit V1 de 30 pines",
        izq=["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26",
             "D27", "D14", "D12", "D13", "GND", "VIN"],
        der=["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2",
             "RX2", "D4", "D2", "D15", "GND", "3V3"],
        v5=("izq", 14), gnd=("der", 13), trig=("der", 7), echo=("der", 6),
        gpio_trig=5, gpio_echo=18, rotulo_5v="VIN = 5 V del USB",
        col_placa="ESP32 DevKit",
        tabla=[("VIN (5 V)", "5 V del USB"), ("GND", "tierra común"),
               ("GPIO 5 (D5)", "directo"), ("GPIO 18 (D18)", "divisor 1k/2k")],
    ),
    "esp32c5": dict(
        archivo="conexion-esp32c5", forma="devkitc", chip="ESP32-C5", lado="izq",
        titulo="ESP32-C5-DevKitC-1 + HC-SR04 — medidor de distancia",
        sub="Vista de arriba (antena arriba, USB abajo) · J1 a la izquierda, J3 a la derecha",
        aria="una ESP32-C5-DevKitC-1",
        izq=["3V3", "RST", "2", "3", "0", "1", "6", "7", "8", "9", "10", "26", "25", "5V", "G", "NC"],
        der=["G", "TX0", "RX0", "24", "23", "N/15", "27", "4", "5", "NC", "28", "G", "14", "13", "G", "NC"],
        v5=("izq", 13), gnd=("der", 11), trig=("der", 7), echo=("der", 8),
        gpio_trig=4, gpio_echo=5, rotulo_5v="5V del DevKit (J1, pin 14)",
        col_placa="C5-DevKitC-1",
        tabla=[("5V (J1-14)", "5 V del USB"), ("G (J3-12)", "tierra común"),
               ("GPIO 4 (J3-8)", "directo"), ("GPIO 5 (J3-9)", "divisor 1k/2k")],
    ),
    "esp32c6": dict(
        archivo="conexion-esp32c6", forma="devkitc", chip="ESP32-C6", lado="der",
        titulo="ESP32-C6-DevKitC-1 + HC-SR04 — medidor de distancia",
        sub="Vista de arriba (antena arriba, USB abajo) · todo va al conector J1 (izquierda)",
        aria="una ESP32-C6-DevKitC-1",
        izq=["3V3", "RST", "4", "5", "6", "7", "0", "1", "8", "10", "11", "2", "3", "5V", "G", "NC"],
        der=["G", "TX", "RX", "15", "23", "22", "21", "20", "19", "18", "9", "G", "13", "12", "G", "NC"],
        v5=("izq", 13), gnd=("izq", 14), trig=("izq", 11), echo=("izq", 12),
        gpio_trig=2, gpio_echo=3,
        col_placa="C6-DevKitC-1",
        tabla=[("5V (J1-14)", "5 V del USB"), ("G (J1-15)", "tierra común"),
               ("GPIO 2 (J1-12)", "directo"), ("GPIO 3 (J1-13)", "divisor 1k/2k")],
    ),
    "esp32c3-supermini": dict(
        archivo="conexion-esp32c3-supermini", forma="supermini", chip="ESP32-C3", lado="izq",
        titulo="ESP32-C3 SuperMini + HC-SR04 — medidor de distancia",
        sub="Vista de arriba (USB-C arriba) · GPIO 3 y 4 están del lado de 5V, GND y 3V3",
        aria="una ESP32-C3 SuperMini",
        izq=["5", "6", "7", "8", "9", "10", "20", "21"],
        der=["5V", "GND", "3V3", "4", "3", "2", "1", "0"],
        v5=("der", 0), gnd=("der", 1), trig=("der", 4), echo=("der", 3),
        gpio_trig=3, gpio_echo=4, nota_mini=True,
        col_placa="C3 SuperMini",
        tabla=[("5V", "5 V del USB-C"), ("GND", "tierra común"),
               ("GPIO 3", "directo"), ("GPIO 4", "divisor 1k/2k")],
    ),
    "esp32c6-supermini": dict(
        archivo="conexion-esp32c6-supermini", forma="supermini", chip="ESP32-C6", lado="der",
        titulo="ESP32-C6 SuperMini + HC-SR04 — medidor de distancia",
        sub="Vista de arriba (USB-C arriba) · orden de pines de la SuperMini de MakerGO",
        aria="una ESP32-C6 SuperMini",
        izq=["TX", "RX", "0", "1", "2", "3", "4", "5", "6", "7"],
        der=["5V", "GND", "3V3", "20", "19", "18", "15", "14", "9", "8"],
        v5=("der", 0), gnd=("der", 1), trig=("izq", 4), echo=("izq", 5),
        gpio_trig=2, gpio_echo=3, nota_mini=True,
        col_placa="C6 SuperMini",
        tabla=[("5V", "5 V del USB-C"), ("GND", "tierra común"),
               ("GPIO 2", "directo"), ("GPIO 3", "divisor 1k/2k")],
    ),
    "esp32c5-supermini": dict(
        archivo="conexion-esp32c5-supermini", forma="esquema", chip="ESP32-C5", lado="izq",
        titulo="ESP32-C5 SuperMini + HC-SR04 — medidor de distancia",
        sub="Placa ESQUEMÁTICA: solo los pines que se usan, NO en su orden real",
        aria="una ESP32-C5 SuperMini (dibujo esquemático)",
        izq=[],
        der=["5V", "GPIO 4", "GPIO 5", None, None, "GND"],
        v5=("der", 0), gnd=("der", 5), trig=("der", 1), echo=("der", 2),
        gpio_trig=4, gpio_echo=5, nota_mini=True,
        col_placa="C5 SuperMini",
        tabla=[("5V", "5 V del USB-C"), ("GND", "tierra común"),
               ("GPIO 4", "directo"), ("GPIO 5", "divisor 1k/2k")],
    ),
}


def placa_dibujo(p, bx1, by1):
    """Dibuja la placa. Devuelve (svg, {(lado, indice): (x, y)}, abajo)."""
    forma = p["forma"]
    ancho = {"devkit_esp32": 200, "devkitc": 200, "supermini": 180, "esquema": 190}[forma]
    arriba = {"devkit_esp32": 98, "devkitc": 86, "supermini": 64, "esquema": 70}[forma]
    abajo_extra = {"devkit_esp32": 62, "devkitc": 128, "supermini": 92, "esquema": 34}[forma]
    bx2 = bx1 + ancho
    cx = (bx1 + bx2) / 2
    padL, padR = bx1 + 16, bx2 - 16
    y0 = by1 + arriba
    filas = max(len(p["izq"]), len(p["der"]))
    by2 = y0 + PASO * (filas - 1) + abajo_extra
    o = []
    trazo = ' stroke-dasharray="8 6"' if forma == "esquema" else ""
    o.append(f'<rect x="{bx1}" y="{by1}" width="{ancho}" height="{by2 - by1}" rx="8" '
             f'fill="#FFFFFF" stroke="{INK}" stroke-width="2"{trazo}/>')
    pie = by2

    if forma in ("devkit_esp32", "devkitc"):
        mx = cx - 48
        o.append(rect(mx, by1 + 10, 96, 200 if forma == "devkit_esp32" else 176, "#EEF0F1"))
        o.append(rect(mx, by1 + 10, 96, 46))
        xs = [mx + 10 + 12 * k for k in range(7)]
        d = f"M {xs[0]} {by1 + 46}"
        for k in range(1, 7):
            d += f" V {by1 + 20 if k % 2 else by1 + 40} H {xs[k]}"
        d += f" V {by1 + 20}"
        o.append(f'<path d="{d}" stroke="{MUTED}" stroke-width="2" fill="none"/>')
        alto_mod = 136 if forma == "devkit_esp32" else 114
        o.append(rect(mx + 8, by1 + 66, 80, alto_mod, "#DCE0E3", MUTED, 1, 2))
        if forma == "devkit_esp32":
            o.append(t(cx, by1 + 128, "ESP32-", "pin", MUTED, "middle"))
            o.append(t(cx, by1 + 142, "WROOM-32", "pin", MUTED, "middle"))
            o.append(t(cx, by1 + 288, "ESP32", "chip", INK, "middle"))
            o.append(t(cx, by1 + 306, "DevKit V1", "lbl2", INK, "middle"))
            o.append(t(cx, by1 + 322, "30 pines", "lbl2", MUTED, "middle"))
            o.append(rect(cx - 50, by2 - 42, 18, 14, "#E4E6E3", INK, 1, 2))
            o.append(rect(cx + 32, by2 - 42, 18, 14, "#E4E6E3", INK, 1, 2))
            o.append(t(cx - 41, by2 - 14, "EN", "pin", MUTED, "middle"))
            o.append(t(cx + 41, by2 - 14, "BOOT", "pin", MUTED, "middle"))
            o.append(rect(cx - 20, by2 - 12, 40, 24, "#B8BEC3"))
            o.append(t(cx, by2 + 30, "USB", "lbl2", MUTED, "middle"))
            pie = by2 + 34
        else:
            o.append(t(cx, by1 + 128, p["chip"] + "-", "pin", MUTED, "middle"))
            o.append(t(cx, by1 + 142, "WROOM-1", "pin", MUTED, "middle"))
            yl = y0 + PASO * (filas - 1) + 36
            o.append(t(cx, by1 + 262, p["chip"], "chip", INK, "middle"))
            o.append(t(cx, by1 + 280, "DevKitC-1", "lbl2", INK, "middle"))
            # botones RESET / BOOT y los dos USB-C (UART izq, USB der)
            o.append(rect(cx - 52, yl - 8, 22, 16, "#E4E6E3", INK, 1, 3))
            o.append(rect(cx + 30, yl - 8, 22, 16, "#E4E6E3", INK, 1, 3))
            o.append(t(cx - 41, yl + 22, "RESET", "pin9", MUTED, "middle"))
            o.append(t(cx + 41, yl + 22, "BOOT", "pin9", MUTED, "middle"))
            for ux, nombre in ((cx - 56, "UART"), (cx + 22, "USB")):
                o.append(rect(ux, by2 - 34, 34, 46, "#B8BEC3"))
                o.append(t(ux + 17, by2 + 28, nombre, "lbl2", MUTED, "middle"))
            pie = by2 + 32
    elif forma == "supermini":
        o.append(rect(cx - 24, by1 - 14, 48, 30, "#B8BEC3", INK, 1.5, 5))
        o.append(t(cx, by1 + 34, "USB-C", "pin9", MUTED, "middle"))
        ym = y0 + PASO * (filas - 1) / 2
        o.append(rect(cx - 30, ym - 30, 60, 60, "#2B3135", INK, 1.5, 3))
        o.append(t(cx, ym - 4, p["chip"].replace("ESP32-", ""), "chip", "#FFFFFF", "middle"))
        o.append(t(cx, ym + 13, "chip", "pin9", "#C9CED3", "middle"))
        ya = by2 - 40
        o.append(rect(cx - 40, ya - 12, 80, 24, "#EEF0F1", MUTED, 1, 2))
        o.append(t(cx, ya + 4, "antena", "pin9", MUTED, "middle"))
        o.append(t(cx, by2 - 10, p["chip"] + " SuperMini", "pin9b", INK, "middle"))
    else:   # esquema
        ym = y0 + PASO * 1
        o.append(t(bx1 + 18, ym - 4, p["chip"], "chip", INK))
        o.append(t(bx1 + 18, ym + 13, "SuperMini", "lbl2", INK))
        o.append(t(bx1 + 18, ym + 44, "(esquema)", "lbl2", MUTED))
        o.append(t(cx + 40, y0 + PASO * 3.5 + 4, "· · ·", "pin", MUTED, "middle"))

    pads = {}
    for lado, lista, xp, xt, anc in (("izq", p["izq"], padL, padL + 10, "start"),
                                     ("der", p["der"], padR, padR - 10, "end")):
        for i, nombre in enumerate(lista):
            if nombre is None:
                continue
            y = y0 + PASO * i
            pads[(lado, i)] = (xp, y)
            color = p["_usados"].get((lado, i))
            if color:
                o.append(f'<circle cx="{xp}" cy="{y}" r="5.5" fill="{color}" stroke="{INK}" stroke-width="1"/>')
                o.append(t(xt, y + 4, nombre, "pinb", color if color != BLK else INK, anc))
            else:
                o.append(f'<circle cx="{xp}" cy="{y}" r="4" fill="#FFFFFF" stroke="{MUTED}" stroke-width="1.3"/>')
                o.append(t(xt, y + 4, nombre, "pin", MUTED, anc))
    if forma == "devkitc":
        o.append(t(padL, y0 - 16, "J1", "pin9b", MUTED, "middle"))
        o.append(t(padR, y0 - 16, "J3", "pin9b", MUTED, "middle"))
    return o, pads, pie, (bx1, bx2)


# ---------------- rutas especiales (pines del lado lejano) ----------------
def ruta_5v_por_arriba(pad, col, bx1):
    """5 V desde el lado IZQUIERDO de una placa que esta a la izquierda:
    sale por fuera, sube, cruza por arriba y llega a VCC por abajo."""
    x, y = pad
    canal = bx1 - 30
    return [[(x, y), (canal, y), (canal, 84), (600, 84), (600, 310), (col["VCC"], 310), (col["VCC"], PIN_FIN)]]


def rutas_c6_supermini(pads, p, col, bx2):
    """C6 SuperMini: 5V y GND estan del lado derecho (lejos del sensor).
    5V da la vuelta por arriba y entra a VCC por la izquierda del sensor;
    GND baja por la derecha del sensor."""
    x5, y5 = pads[p["v5"]]
    xg, yg = pads[p["gnd"]]
    v5 = [[(x5, y5), (bx2 + 40, y5), (bx2 + 40, 70), (40, 70), (40, 310), (col["VCC"], 310), (col["VCC"], PIN_FIN)]]
    gnd = [[(xg, yg), (bx2 + 22, yg), (bx2 + 22, 86), (410, 86), (410, 304), (col["GND"], 304)]]
    return v5, gnd


def diagrama_placa(clave):
    p = PLACAS[clave]
    W = 1000
    p["_usados"] = {p["v5"]: RED, p["gnd"]: BLK, p["trig"]: TRIG, p["echo"]: ECHO}
    placa_izq = p["lado"] == "izq"
    sx1 = 620 if placa_izq else 80
    o_sensor, col = sensor(sx1)
    xe, xg = col["Echo"], col["GND"]
    lado_cerca = "der" if placa_izq else "izq"
    ancho = {"devkit_esp32": 200, "devkitc": 200, "supermini": 180, "esquema": 190}[p["forma"]]
    bx1_base = 90 if placa_izq else W - 90 - ancho

    # Se baja la placa lo necesario para que quepa el divisor sin que
    # ningun cable atraviese una resistencia.
    for bajar in range(0, 400, 2):
        by1 = 112 + bajar
        o_placa, pads, pie, (bx1, bx2) = placa_dibujo(p, bx1_base, by1)
        cerca = [k for k in ("v5", "gnd", "trig", "echo") if p[k][0] == lado_cerca]
        if any(pads[p[k]][1] < 300 for k in cerca):
            continue
        redes = {}
        for k, c in (("v5", "VCC"), ("trig", "Trig"), ("gnd", "GND")):
            if p[k][0] == lado_cerca:
                x, y = pads[p[k]]
                if k == "gnd":
                    redes[k] = [[(x, y), (col[c], y)]]
                else:
                    redes[k] = [[(x, y), (col[c], y), (col[c], PIN_FIN)]]
        if clave == "esp32c6-supermini":
            redes["v5"], redes["gnd"] = rutas_c6_supermini(pads, p, col, bx2)
        elif p["v5"][0] != lado_cerca:
            redes["v5"] = ruta_5v_por_arriba(pads[p["v5"]], col, bx1)
        xpe, nodo = pads[p["echo"]]
        # altura de la tierra del divisor
        yg = pads[p["gnd"]][1] if p["gnd"][0] == lado_cerca else None
        gnd_cruza_eco = yg is not None and placa_izq          # la linea GND pasa por la columna Echo
        if gnd_cruza_eco and yg - nodo >= 76:
            ybot = yg
        else:
            ybot = nodo + 110
        if gnd_cruza_eco and nodo < yg < ybot:
            continue
        # la columna GND del sensor baja hasta ybot
        y_col_g = max(ybot, max(y for poli in redes["gnd"] for _, y in poli if poli[-1][0] == xg))
        redes["gnd"].append([(xg, PIN_FIN), (xg, y_col_g)])
        if not (gnd_cruza_eco and ybot == yg):
            redes["gnd"].append([(xe, ybot), (xg, ybot)])
        lista = [(RED, redes["v5"]), (BLK, redes["gnd"]), (TRIG, redes["trig"]),
                 (ECHO, [[(xpe, nodo), (xe, nodo)]])]
        prohibidos = cruces_en_x(lista, xe, excepto={3})
        r1 = hueco(PIN_FIN + 12, nodo - 12, 42, prohibidos)
        r2 = hueco(nodo + 12, ybot - 12, 46, prohibidos, centrado=True)
        if r1 is None or r2 is None:
            continue
        break
    else:
        raise RuntimeError(f"No cupo el divisor en {clave}")

    r1a, r1b, r2a, r2b = r1, r1 + 42, r2, r2 + 46
    lista[3] = (ECHO, [[(xe, PIN_FIN), (xe, r1a)], [(xe, r1b), (xe, nodo)], [(xe, nodo), (xe, r2a)],
                       [(xpe, nodo), (xe, nodo)]])
    lista[1][1].append([(xe, r2b), (xe, ybot)])

    H_cont = max(pie, ybot, max(y for _, polis in lista for poli in polis for _, y in poli)) + 40
    o = []
    o.append(f'<rect width="{W}" height="__H__" fill="{BG}"/>')
    o.append(t(24, 32, p["titulo"], "ttl"))
    o.append(t(24, 52, p["sub"], "sub", RED if p["forma"] == "esquema" else MUTED))
    o += o_placa
    o += o_sensor
    o += dibujar_cables(lista)
    o.append(resistencia_v(xe, r1a, r1b))
    o.append(resistencia_v(xe, r2a, r2b))
    o.append(t(xe + 13, (r1a + r1b) // 2 + 5, "1 kΩ", "val"))
    o.append(t(xe + 13, (r2a + r2b) // 2 + 5, "2 kΩ", "val"))
    o.append(t(xe - 8, PIN_FIN + 10, "5 V", "pinb", ECHO, "end"))
    o.append(t(xe - 10, nodo + 16, "nodo", "pinb", ECHO, "end"))

    # rotulos de los cables, junto a la placa
    def rot(k, texto, color):
        if p[k][0] != lado_cerca:
            return
        x, y = pads[p[k]]
        if placa_izq:
            o.append(t(x + 26, y - 7, texto, "wl", color))
        else:
            o.append(t(x - 26, y - 7, texto, "wl", color, "end"))
    gt, ge = p["gpio_trig"], p["gpio_echo"]
    rot("trig", f"GPIO {gt} → TRIG (directo)", TRIG)
    rot("echo", f"GPIO {ge} ← ECHO (ya en 3.3 V)", ECHO)
    rot("v5", "5V → VCC", RED)
    rot("gnd", "GND (tierra común)", BLK)
    if clave == "esp32c6-supermini":
        o.append(t(820, 63, "5 V", "wl", RED, "middle"))
        o.append(t(660, 103, "GND (tierra común)", "wl", BLK, "middle"))
    elif p["v5"][0] != lado_cerca:
        o.append(t(330, 77, "5 V", "wl", RED, "middle"))
        cy = (84 + pads[p["v5"]][1]) / 2
        o.append(t(bx1 - 40, cy, p["rotulo_5v"], "wl", RED, "middle", f' transform="rotate(-90 {bx1 - 40} {cy})"'))
    # puntos donde los cables llegan a la placa
    for k, c in (("v5", RED), ("gnd", BLK), ("trig", TRIG), ("echo", ECHO)):
        x, y = pads[p[k]]
        o.append(dot(x, y, c, 3))

    filas = [("VCC", *p["tabla"][0], RED), ("GND", *p["tabla"][1], BLK),
             ("Trig", *p["tabla"][2], TRIG), ("Echo", *p["tabla"][3], ECHO)]
    texto_q = [("¿Por qué el divisor?", "chip", ECHO),
               ("Echo responde con 5 V y los", "lbl2", INK),
               ("pines de esta placa son de 3.3 V.", "lbl2", INK),
               ("5 V × 2k / (1k + 2k) = 3.3 V", "wl", INK),
               ("TRIG va directo: el sensor", "lbl2", MUTED),
               ("toma 3.3 V como un «1».", "lbl2", MUTED)]
    pie_der = f"Pines según config.h: TRIG = GPIO {gt} · ECHO = GPIO {ge}"
    return cerrar(o, W, H_cont, p, filas, texto_q, pie_der)


def cerrar(o, W, y_tabla, p, filas, texto_q, pie_der):
    """Tabla de conexion, recuadro, nota de SuperMini y pie."""
    tx, ty = 24, y_tabla + 20
    tw, alto = 470, 26
    cols = [tx + 26, tx + 116, tx + 290]
    o.append(t(tx, ty - 8, "Tabla de conexión", "chip"))
    o.append(rect(tx, ty, tw, alto * 5, "#FFFFFF", INK, 1.5, 4))
    o.append(rect(tx, ty, tw, alto, "#EEF0F1", INK, 1.5, 4))
    for c, s in zip(cols, ("HC-SR04", p["col_placa"], "Nota")):
        o.append(t(c, ty + 17, s, "wl", INK))
    for i, (a, b, n, colr) in enumerate(filas):
        y = ty + alto * (i + 1)
        o.append(f'<path d="M {tx} {y} H {tx + tw}" stroke="{LINE}" stroke-width="1"/>')
        o.append(f'<path d="M {tx + 9} {y + 13} H {tx + 19}" stroke="{colr}" stroke-width="5" stroke-linecap="round"/>')
        o.append(t(cols[0], y + 17, a, "lbl", INK))
        o.append(t(cols[1], y + 17, b, "lbl", INK))
        o.append(t(cols[2], y + 17, n, "lbl2", MUTED))

    qw, qh = 300, 130
    qx, qy = W - 24 - qw, ty
    o.append(rect(qx, qy, qw, qh, "#FFF6EC", ECHO, 1.5, 6))
    ys = [22, 44, 60, 84, 108, 122]
    for (s, cls, c), dy in zip(texto_q, ys):
        o.append(t(qx + 12, qy + dy, s, cls, c))

    y = ty + max(alto * 5, qh) + 24
    if p.get("nota_mini"):
        o.append(rect(24, y, W - 48, 50, NOTA_BG, "#C9A227", 1.5, 6))
        o.append(t(40, y + 21, "Ojo — Guíate por la serigrafía de tu placa: el orden de los pines cambia según el fabricante.",
                   "wl", INK))
        o.append(t(40, y + 38, "Busca los rótulos 5V, GND y el número de GPIO impresos junto a cada pin.", "lbl2", MUTED))
        y += 50 + 24
    H = y + 46
    o.append(f'<path d="M 24 {H - 40} H {W - 24}" stroke="{LINE}" stroke-width="1"/>')
    o.append(t(24, H - 18, "Desarrollado por Tostatronic — Ing. Jorge Alvarado", "lbl2", MUTED))
    o.append(t(W - 24, H - 18, pie_der, "lbl2", MUTED, "end"))
    o.append("</svg>")
    cab = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'role="img" aria-label="Conexión de un sensor ultrasónico HC-SR04 a {p["aria"]}'
           f'{"" if p.get("sin_divisor") else ", con divisor de voltaje de 1 kΩ y 2 kΩ en la línea ECHO"}">',
           "<style>.w { fill: none; stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; }</style>"]
    o[0] = o[0].replace("__H__", str(H))
    return "\n".join(cab + o)


# ============================================================================
#  ARDUINO UNO R3 (horizontal: USB a la izquierda)
# ============================================================================
def diagrama_uno():
    W = 1000
    p = dict(col_placa="Arduino UNO", aria="un Arduino UNO R3 (sin divisor: el UNO es de 5 V)",
             sin_divisor=True)
    bx1, by1, ancho, alto = 60, 380, 560, 420
    bx2, by2 = bx1 + ancho, by1 + alto
    mm = ancho / 68.58                          # escala: la placa mide 68.6 x 53.3 mm
    X = lambda d: round(bx1 + d * mm, 1)
    o = [f'<rect width="{W}" height="__H__" fill="{BG}"/>',
         t(24, 32, "Arduino UNO + HC-SR04 — medidor de distancia", "ttl"),
         t(24, 52, "UNO visto desde arriba (USB a la izquierda) · todo a 5 V: ECHO va directo, sin divisor",
           "sub", MUTED)]
    o_sensor, col = sensor(620)

    # placa
    o.append(f'<rect x="{bx1}" y="{by1}" width="{ancho}" height="{alto}" rx="10" fill="#FFFFFF" '
             f'stroke="{INK}" stroke-width="2"/>')
    o.append(rect(bx1 - 14, by1 + 50, 70, 92, "#B8BEC3", INK, 1.5, 3))      # USB-B
    o.append(t(bx1 + 21, by1 + 102, "USB", "lbl2", INK, "middle"))
    o.append(rect(bx1 - 10, by2 - 110, 66, 74, "#2B3135", INK, 1.5, 3))     # jack
    o.append(t(bx1 + 23, by2 - 69, "DC", "lbl2", "#FFFFFF", "middle"))
    o.append(rect(X(30), by1 + 230, X(64) - X(30), 52, "#2B3135", INK, 1.5, 3))   # ATmega328P DIP-28
    o.append(t((X(30) + X(64)) / 2, by1 + 261, "ATmega328P", "lbl2", "#FFFFFF", "middle"))
    o.append(t(X(28), by1 + 190, "Arduino UNO R3", "chip", INK))
    o.append(rect(X(60), by1 + 112, 22, 16, "#E4E6E3", INK, 1, 3))           # boton reset
    o.append(t(X(60) + 11, by1 + 144, "RESET", "pin9", MUTED, "middle"))

    # tiras: (distancia en mm desde el borde izquierdo, rotulo)
    arriba = [(18.80, "SCL"), (21.34, "SDA"), (23.88, "AREF"), (26.42, "GND"), (28.96, "13"),
              (31.50, "12"), (34.04, "~11"), (36.58, "~10"), (39.12, "~9"), (41.66, "8")]
    arriba += [(45.72 + 2.54 * k, n) for k, n in enumerate(["7", "~6", "~5", "4", "~3", "2", "TX 1", "RX 0"])]
    abajo = [(27.94 + 2.54 * k, n) for k, n in
             enumerate(["NC", "IOREF", "RESET", "3.3V", "5V", "GND", "GND", "Vin"])]
    abajo += [(50.80 + 2.54 * k, f"A{k}") for k in range(6)]
    ya, yb = by1 + 18, by2 - 18
    usados = {("a", "~10"): ECHO, ("a", "~9"): TRIG, ("b", "5V"): RED}
    gnd_usado = 40.64                           # el primer GND de POWER
    pos = {}
    for tira, lista, y in (("a", arriba, ya), ("b", abajo, yb)):
        o.append(rect(X(lista[0][0]) - 10, y - 9, X(lista[-1][0]) - X(lista[0][0]) + 20, 18, "#2B3135", INK, 1, 2))
        for d, n in lista:
            x = X(d)
            color = usados.get((tira, n))
            if tira == "b" and n == "GND" and d == gnd_usado:
                color = BLK
            pos[(tira, n if not (n == "GND" and tira == "b") else f"GND{d}")] = (x, y)
            if color:
                o.append(f'<circle cx="{x}" cy="{y}" r="8" fill="#FFFFFF"/>')
                o.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}" stroke="{INK}" stroke-width="1"/>')
            else:
                o.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="#8A939B"/>')
            cls, fill = ("pin9b", color if color != BLK else INK) if color else ("pin9", MUTED)
            if tira == "a":
                o.append(t(x + 3.5, y + 16, n, cls, fill, "end", f' transform="rotate(-90 {x + 3.5} {y + 16})"'))
            else:
                o.append(t(x + 3.5, y - 16, n, cls, fill, "start", f' transform="rotate(-90 {x + 3.5} {y - 16})"'))
    o.append(t(X(30), ya + 64, "DIGITAL (PWM ~)", "pin9", MUTED))
    o.append(t(X(30), yb - 60, "POWER", "pin9", MUTED))
    o.append(t(X(50.8), yb - 60, "ANALOG IN", "pin9", MUTED))

    x10, _ = pos[("a", "~10")]
    x9, _ = pos[("a", "~9")]
    x5v, _ = pos[("b", "5V")]
    xgn, _ = pos[("b", f"GND{gnd_usado}")]
    lista = [
        (RED, [[(x5v, yb), (x5v, by2 + 50), (col["VCC"], by2 + 50), (col["VCC"], PIN_FIN)]]),
        (BLK, [[(xgn, yb), (xgn, by2 + 30), (col["GND"], by2 + 30), (col["GND"], PIN_FIN)]]),
        (TRIG, [[(x9, ya), (x9, 344), (col["Trig"], 344), (col["Trig"], PIN_FIN)]]),
        (ECHO, [[(x10, ya), (x10, 316), (col["Echo"], 316), (col["Echo"], PIN_FIN)]]),
    ]
    o += o_sensor
    o += dibujar_cables(lista)
    o.append(t(x10 - 8, 309, "D10 ← ECHO (directo, sin divisor)", "wl", ECHO))
    o.append(t(x9 + 10, 337, "D9 → TRIG", "wl", TRIG))
    o.append(t(x5v - 4, by2 + 66, "5V → VCC", "wl", RED, "end"))
    o.append(t(col["GND"] - 8, by2 + 23, "GND (tierra común)", "wl", BLK, "end"))
    for x, y, c in ((x10, ya, ECHO), (x9, ya, TRIG), (x5v, yb, RED), (xgn, yb, BLK)):
        o.append(dot(x, y, c, 3))

    filas = [("VCC", "5V", "pin 5V de POWER", RED), ("GND", "GND", "tierra común", BLK),
             ("Trig", "D9", "directo", TRIG), ("Echo", "D10", "directo (sin divisor)", ECHO)]
    texto_q = [("¿Y el divisor?", "chip", ECHO),
               ("Aquí no hace falta: el UNO trabaja", "lbl2", INK),
               ("a 5 V, igual que el sensor.", "lbl2", INK),
               ("Echo (5 V) → D10 (5 V) directo", "wl", INK),
               ("Esta versión no lleva WiFi: la", "lbl2", MUTED),
               ("distancia sale por el Monitor Serie.", "lbl2", MUTED)]
    return cerrar(o, W, by2 + 96, p, filas, texto_q,
                  "Pines según UNO_Medidor_Distancia.ino: TRIG = D9 · ECHO = D10")


# ============================================================================
#  VERSION SIMPLE (video vertical 1080 x 1920) - solo ESP32 DevKit
# ============================================================================
def diagrama_simple():
    W, H = 1080, 1920
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
             f'role="img" aria-label="Esquema simple: HC-SR04 a ESP32 con divisor de 1 kΩ y 2 kΩ en ECHO">')
    o.append("<style>.w { fill: none; stroke-width: 12; stroke-linecap: round; stroke-linejoin: round; }</style>")
    o.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    o.append(t(540, 150, "HC-SR04 + ESP32", "sttl", INK, "middle"))

    # sensor
    sx1, sx2, sy1, sy2 = 100, 980, 240, 700
    px = {"VCC": 255, "Trig": 445, "Echo": 635, "GND": 825}
    o.append(f'<rect x="{sx1}" y="{sy1}" width="{sx2 - sx1}" height="{sy2 - sy1}" rx="22" '
             f'fill="#2F6DB0" stroke="{INK}" stroke-width="6"/>')
    o += transductor(320, 440, 150, 3)
    o += transductor(760, 440, 150, 3)
    o.append(t(540, 290, "HC-SR04", "mid", "#FFFFFF", "middle"))
    for nombre, x in px.items():
        o.append(t(x, 676, nombre, "big", "#FFFFFF", "middle"))
        o.append(f'<rect x="{x - 14}" y="{sy2}" width="28" height="26" fill="#2B3135"/>')
        o.append(f'<path d="M {x} {sy2 + 26} V 780" stroke="#8A939B" stroke-width="10" fill="none"/>')

    # ESP32
    ex1, ex2, ey1, ey2 = 100, 980, 1480, 1800
    top = ey1
    # cables
    o.append(w(f"M {px['VCC']} 780 V {top}", RED))
    o.append(w(f"M {px['Trig']} 780 V {top}", TRIG))
    o.append(w(f"M {px['GND']} 780 V {top}", BLK))
    xe = px["Echo"]
    r1a, r1b = 860, 1040        # 1 kOhm en serie
    yn = 1150                   # nodo
    r2a, r2b = 680, 780         # 2 kOhm horizontal (x)
    o.append(w(f"M {xe} 780 V {r1a}", ECHO))
    o.append(w(f"M {xe} {r1b} V {top}", ECHO))
    o.append(w(f"M {xe} {yn} H {r2a}", ECHO))
    o.append(w(f"M {r2b} {yn} H {px['GND']}", BLK))
    o.append(resistencia_v(xe, r1a, r1b, 56).replace('stroke-width="2"', 'stroke-width="7"'))
    o.append(resistencia_h(r2a, r2b, yn, 56).replace('stroke-width="2"', 'stroke-width="7"'))
    o.append(t(xe + 50, (r1a + r1b) // 2 + 18, "1 kΩ", "sval"))
    o.append(t((r2a + r2b) // 2, yn - 50, "2 kΩ", "sval", INK, "middle"))
    o.append(dot(xe, yn, ECHO, 18))
    o.append(dot(px["GND"], yn, BLK, 18))

    o.append(f'<rect x="{ex1}" y="{ey1}" width="{ex2 - ex1}" height="{ey2 - ey1}" rx="22" '
             f'fill="#FFFFFF" stroke="{INK}" stroke-width="6"/>')
    for nombre, x, c in (("VIN 5V", px["VCC"], RED), ("GPIO 5", px["Trig"], TRIG),
                         ("GPIO 18", px["Echo"], ECHO), ("GND", px["GND"], BLK)):
        o.append(f'<circle cx="{x}" cy="{top}" r="20" fill="{c}" stroke="{INK}" stroke-width="4"/>')
        o.append(t(x, top + 78, nombre, "mid", c if c != BLK else INK, "middle"))
    o.append(t(540, 1730, "ESP32", "blk", INK, "middle"))

    o.append(t(540, 1880, "Desarrollado por Tostatronic — Ing. Jorge Alvarado", "foot", MUTED, "middle"))
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    for clave in PLACAS:
        (DOCS / f"{PLACAS[clave]['archivo']}.svg").write_text(diagrama_placa(clave), encoding="utf-8")
    (DOCS / "conexion-uno.svg").write_text(diagrama_uno(), encoding="utf-8")
    (DOCS / "conexion-esp32-simple.svg").write_text(diagrama_simple(), encoding="utf-8")
    print("SVG escritos en", DOCS)
