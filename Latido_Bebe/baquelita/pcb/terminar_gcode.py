"""Toma los .nc que genera `tostatronic-cnc gerber` (../cnc/gerber_*.nc) y deja los LATIDO_*.nc:

- encabezado con la herramienta y el punto donde se toca Z0 (cobre que queda libre);
- en los barrenos sale despacio de cada uno y viaja a Z5 (igual que en el Proyecto 5: con salida rapida la
  broca de 1.2 se llego a arrastrar);
- en el contorno, antes de cortar la placa, agranda los 2 M3 de 1.0 (guia) a 3.2 mm con la fresa de 1.0.

Correr despues de diseno.py y del CLI (ver ../LEEME.md).
"""
import math, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
CNC = os.path.join(AQUI, '..', 'cnc')
ANCHO, ALTO = 30.7, 65.4            # la cara inferior va en espejo: X' = ANCHO - X
M3_ARRIBA = [(7.3, 63.2), (3.0, 2.2)]                       # los imprime diseno.py (vistos de arriba)
M3 = [(round(ANCHO - x, 3), y) for x, y in M3_ARRIBA]
TOQUE = (17.0, 52.0)                # cobre libre: debajo de la ESP32-C3, entre sus dos filas de pines (vista del cobre)
R_FRESA = (3.2 - 1.0) / 2           # radio de la trayectoria para dejar 3.2 mm con fresa de 1.0
Z_SALIDA, F_SALIDA, Z_VIAJE = 1.0, 30, 5.0

ARCHIVOS = [
    ('gerber_1_aislamiento.nc', 'LATIDO_1_aislamiento.nc', 'V-bit 0.3 mm, ancho efectivo 0.2'),
    ('gerber_2_barrenos_1_0mm.nc', 'LATIDO_2_barrenos_1_0mm.nc', 'broca 1.0 mm'),
    ('gerber_2_barrenos_1_2mm.nc', 'LATIDO_2_barrenos_1_2mm.nc', 'broca 1.2 mm'),
    ('gerber_3_contorno.nc', 'LATIDO_3_contorno.nc', 'fresa recta 1.0 mm'),
]


def m3_gcode(profundidades):
    out = []
    for cx, cy in M3:
        out.append('G0 Z2.000')
        out.append(f'G0 X{cx + R_FRESA:.3f} Y{cy:.3f}')
        for z in profundidades:
            out.append(f'G1 Z{z:.3f} F50')
            for i in range(1, 33):
                a = 2 * math.pi * i / 32
                out.append(f'G1 X{cx + R_FRESA * math.cos(a):.3f} Y{cy + R_FRESA * math.sin(a):.3f} F100')
    return out


def salida_segura(cuerpo):
    out = []
    for i, l in enumerate(cuerpo):
        if l == 'G0 Z2.000' and i > 0 and re.match(r'G1 Z-', cuerpo[i - 1]):
            out += [f'G1 Z{Z_SALIDA:.3f} F{F_SALIDA}', f'G0 Z{Z_VIAJE:.3f}']
        else:
            out.append(l)
    assert sum(l.startswith('G1 Z-') for l in out) == sum(l.startswith(f'G0 Z{Z_VIAJE:.3f}') for l in out)
    return out


for origen, destino, herramienta in ARCHIVOS:
    ruta = os.path.join(CNC, origen)
    lineas = open(ruta, encoding='utf-8').read().splitlines()
    titulo = lineas[0].replace('( gerber -', '( LATIDO baquelita v1 -')
    extra = [
        titulo,
        f'( Placa de {ANCHO:g} x {ALTO:g} mm. Fresar la cara de cobre; X0 Y0 = esquina inf-izq vista desde el cobre. Z0 = cobre )',
        f'( ANTES DE CORRER: con la {herramienta} puesta, baja en X{TOQUE[0]:g} Y{TOQUE[1]:g}, cobre libre, hasta tocar y fija Z0 )',
    ]
    cuerpo = [l for l in lineas[1:] if 'X0 Y0 = esquina' not in l]
    if 'barrenos' in origen:
        cuerpo = salida_segura(cuerpo)
        extra.append(f'( Sale de cada barreno despacio, G1 a Z{Z_SALIDA:g} F{F_SALIDA}, y viaja a Z{Z_VIAJE:g} )')
    if 'contorno' in origen:
        zs = sorted({float(z) for z in re.findall(r'Z(-\d+\.\d+)', '\n'.join(cuerpo))}, reverse=True)
        extra.append('( Primero agranda los 2 M3 de 1.0 a 3.2 mm: ' + '  '.join(f'X{x:g} Y{y:g}' for x, y in M3) + ' )')
        i = cuerpo.index('G0 Z2.000')      # primera subida antes del primer corte
        cuerpo = cuerpo[:i] + m3_gcode(zs) + cuerpo[i:]
    with open(os.path.join(CNC, destino), 'w', newline='\n') as f:
        f.write('\n'.join(extra + cuerpo) + '\n')
    os.remove(ruta)
    print(destino, len(cuerpo), 'lineas')

rep = os.path.join(CNC, 'gerber_reporte.txt')
if os.path.exists(rep):
    texto = open(rep, encoding='utf-8').read().replace('gerber_', 'LATIDO_')
    texto += (f'\nNota (pcb/terminar_gcode.py): los .nc se renombraron de gerber_* a LATIDO_*, llevan el punto de toque de Z0\n'
              f'(X{TOQUE[0]:g} Y{TOQUE[1]:g}, cobre libre), los barrenos salen despacio y el contorno agranda primero los 2 M3 de 1.0\n'
              f'a 3.2 mm. El aviso de los "2 barrenos fuera del cobre" son esos M3 (no llevan pad): es lo esperado.\n')
    with open(os.path.join(CNC, 'LATIDO_reporte.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(texto)
    os.remove(rep)
